import unittest
from pathlib import Path

from PySide6.QtGui import QImageReader

from app.version import APP_VERSION


ROOT = Path(__file__).resolve().parents[1]


class ReleaseScreenshotTests(unittest.TestCase):
    def test_readme_matches_release(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"version-{APP_VERSION}-blue", readme)
        self.assertIn(f"Current version: `{APP_VERSION}`", readme)
        self.assertIn(f"## Screenshots ({APP_VERSION})", readme)
        self.assertIn(f'alt="Transcriber-LP {APP_VERSION} ', readme)
        self.assertIn('media="(prefers-color-scheme: dark)"', readme)
        for theme, attr in (("light", "src"), ("night", "srcset")):
            name = f"docs/transcriber-lp-screenshot-{theme}.png"
            self.assertIn(f'{attr}="{name}"', readme)
            self.assertIn(f"]({name})", readme)

    def test_both_captures_are_current(self):
        images = []
        for theme in ("light", "night"):
            path = ROOT / "docs" / f"transcriber-lp-screenshot-{theme}.png"
            reader = QImageReader(str(path))
            image = reader.read()
            self.assertFalse(image.isNull(), reader.errorString())
            self.assertEqual(image.text("Version"), APP_VERSION, path.name)
            self.assertEqual(image.textKeys(), ["Version"])
            images.append(image)
        self.assertEqual(images[0].size(), images[1].size())
        self.assertNotEqual(images[0], images[1])
