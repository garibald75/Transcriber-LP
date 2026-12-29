import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from app.core.downloads import DownloadCancelled
from app.core.model_manager import ModelDefinition, ModelManager


def response(status, chunks, **headers):
    reply = MagicMock(status_code=status, headers=headers)
    reply.__enter__.return_value = reply
    reply.iter_content.return_value = iter(chunks)
    return reply


class ModelTransferTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.manager = ModelManager(self.root, self.root)
        digest = hashlib.sha256(b"abcdef").hexdigest()
        self.model = ModelDefinition("base", "ggml-base.bin", "Base", "", True, "", digest)
        self.target = self.root / self.model.filename
        self.target.write_bytes(b"old")

    def download(self, reply, **kwargs):
        with patch("app.core.downloads.requests.get", return_value=reply) as get:
            self.manager.download_model("base", definition=self.model, **kwargs)
        return get.call_args.kwargs["headers"]

    def pause(self):
        progress = []
        with self.assertRaises(DownloadCancelled):
            self.download(response(200, [b"abc", b"def"]), cancelled=lambda: 3 in progress,
                          progress_cb=lambda done, total: progress.append(done))
        self.assertEqual(self.target.read_bytes(), b"old")
        self.assertEqual(next(self.root.glob("*.part")).read_bytes(), b"abc")

    def test_partial_download_resumes_at_verified_offset(self):
        self.pause()
        progress = []
        reply = response(206, [b"def"], **{"Content-Range": "bytes 3-5/6"})
        headers = self.download(reply, progress_cb=lambda *args: progress.append(args))
        self.assertEqual(headers["Range"], "bytes=3-")
        self.assertEqual(progress, [(3, 6), (6, 6)])
        self.assertEqual(self.target.read_bytes(), b"abcdef")
        self.assertFalse(list(self.root.glob("*.part")))

    def test_full_response_replaces_partial(self):
        self.pause()
        self.download(response(200, [b"abcdef"]))
        self.assertEqual(self.target.read_bytes(), b"abcdef")

    def test_bad_range_never_appends(self):
        self.pause()
        with self.assertRaises(ValueError):
            self.download(response(206, [b"cdef"], **{"Content-Range": "bytes 2-5/6"}))
        self.assertEqual(next(self.root.glob("*.part")).read_bytes(), b"abc")
        self.assertEqual(self.target.read_bytes(), b"old")

    def test_corrupt_partial_never_replaces_installation(self):
        self.pause()
        with self.assertRaises(ValueError):
            self.download(response(206, [b"bad"], **{"Content-Range": "bytes 3-5/6"}))
        self.assertFalse(list(self.root.glob("*.part")))
        self.assertEqual(self.target.read_bytes(), b"old")

    def test_complete_partial_is_verified_after_range_rejection(self):
        self.pause()
        next(self.root.glob("*.part")).write_bytes(b"abcdef")
        self.download(response(416, [], **{"Content-Range": "bytes */6"}))
        self.assertEqual(self.target.read_bytes(), b"abcdef")

    def test_short_transfer_stays_partial(self):
        with self.assertRaises(OSError):
            self.download(response(200, [b"abc"], **{"Content-Length": "6"}))
        self.assertEqual(next(self.root.glob("*.part")).read_bytes(), b"abc")
        self.assertEqual(self.target.read_bytes(), b"old")
