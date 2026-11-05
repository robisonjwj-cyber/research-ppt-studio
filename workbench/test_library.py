import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from import_library import import_library
from examples import ensure_examples

class LibraryTests(unittest.TestCase):
    def source(self, folder):
        folder.mkdir()
        item = dict(id="13_03-2", group="13", title="Fixture",native=1,text=1,patches=1)
        (folder/"catalog.json").write_text(json.dumps(dict(items=[item],duplicates={})),encoding="utf8")
        for suffix in (".webp","-render.webp",".pptx"):
            (folder/(item["id"]+suffix)).write_bytes(b"fixture")
        return item

    def test_import_and_existing_library(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.source(root/"source")
            self.assertEqual(import_library(root/"source",root/"result"),1)
            self.assertTrue((root/"result/13_03-2.pptx").is_file())
            with self.assertRaises(ValueError):
                import_library(root/"source",root/"result")

    def test_missing_file_keeps_destination_absent(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.source(root/"source")
            (root/"source/13_03-2.webp").unlink()
            with self.assertRaises(ValueError):
                import_library(root/"source",root/"result")
            self.assertFalse((root/"result").exists())

    def test_examples_without_personal_library(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            catalog = ensure_examples(root)
            self.assertEqual(len(catalog["items"]),11)
            for item in catalog["items"]:
                self.assertTrue((root/"generated"/(item["id"]+".svg")).is_file())
                self.assertTrue((root/"generated"/(item["id"]+".pptx")).is_file())
            self.assertEqual(ensure_examples(root),catalog)

if __name__=="__main__":
    unittest.main()
