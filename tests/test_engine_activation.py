import hashlib
import io
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from app.core import engine_manager as em
from app.core.transcriber import Transcriber, TranscriptionOptions


class EngineActivationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        support = patch.object(em, "app_support_dir", return_value=self.root)
        support.start()
        self.addCleanup(support.stop)
        self.previous = em.engine_root() / "v1"
        self.previous.mkdir()
        (self.previous / em.WHISPER_CLI_NAME).write_bytes(b"previous")
        em._write_marker({"dir": "v1", "engine_version": "v1"})

    def install(self, link="lib.1.dylib"):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as archive:
            for name in (em.WHISPER_CLI_NAME, "lib.1.dylib"):
                entry = tarfile.TarInfo(name)
                entry.size = 3
                archive.addfile(entry, io.BytesIO(b"new"))
            alias = tarfile.TarInfo("lib.dylib")
            alias.type = tarfile.SYMTYPE
            alias.linkname = link
            archive.addfile(alias)
        data = buf.getvalue()
        response = MagicMock()
        response.__enter__.return_value = response
        response.iter_content.return_value = [data]
        info = {"version": "v2", "tarball_url": "https://example.invalid/engine",
                "sha256": hashlib.sha256(data).hexdigest()}
        with patch.object(em.requests, "get", return_value=response), patch.object(em, "_post_install"):
            return em.download_and_install(info)

    def test_incompatible_or_hung_engine_preserves_active_version(self):
        for error in [OSError(), subprocess.TimeoutExpired("probe", 10)]:
            with patch.object(em.subprocess, "run", side_effect=error):
                with self.assertRaises(RuntimeError):
                    self.install()
            self.assertEqual(em.active_engine_dir(), self.previous)
            self.assertFalse(list(em.engine_root().glob("staging-*")))

    def test_marker_failure_leaves_previous_engine(self):
        with patch.object(em, "probe_engine"), patch.object(em, "_write_marker", side_effect=OSError):
            with self.assertRaises(OSError):
                self.install()
        self.assertEqual(em.active_engine_dir(), self.previous)
        self.assertFalse(list(em.engine_root().glob("v2-*")))

    def test_switch_only_after_probe_and_manual_restore(self):
        def probe(cli):
            self.assertEqual(em.active_engine_dir(), self.previous)
            self.assertEqual(cli.read_bytes(), b"new")

        with patch.object(em, "probe_engine", side_effect=probe) as check:
            self.assertEqual(self.install(), "v2")
            check.assert_called_once()
        active = em.active_engine_dir()
        self.assertEqual(em.installed_engine_version(), "v2")
        self.assertFalse((active / "lib.dylib").is_symlink())
        self.assertEqual((active / "lib.dylib").read_bytes(), b"new")
        em.use_bundled_engine()
        self.assertIsNone(em.active_engine_dir())
        self.assertTrue(active.exists())
        self.assertTrue(self.previous.exists())

    def test_external_or_circular_alias_is_rejected(self):
        for link in ("../lib.1.dylib", "lib.dylib"):
            with self.assertRaises(ValueError):
                self.install(link)
        self.assertEqual(em.active_engine_dir(), self.previous)

    def test_failed_probe_uses_bundled_engine_for_the_job(self):
        local = self.root / "bundled"
        local.touch()
        opts = TranscriptionOptions(local, local, "en", "txt", output_dir=str(self.root))
        with patch("app.core.transcriber.bundled_bin", return_value=local), \
                patch("app.core.transcriber.probe_engine", side_effect=RuntimeError), \
                patch("app.core.transcriber.temp_dir", return_value=self.root):
            runner = Transcriber()
            def decode(options, wav, base, *args):
                self.assertEqual(runner.whisper_path, local)
                base.with_suffix(".txt").write_text("ok")
            with patch.object(runner, "_decode", side_effect=decode):
                self.assertEqual(runner.transcribe(opts).read_text(), "ok")
        self.assertEqual(em.active_engine_dir(), self.previous)
