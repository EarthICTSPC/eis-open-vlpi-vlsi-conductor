import importlib.util
import json
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("ingest_docs.py")
spec = importlib.util.spec_from_file_location("ingest_docs", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DocumentationIngestionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((Path(__file__).with_name("manifest.json")).read_text())

    def test_accepts_exact_pinned_documentation_url(self):
        record = {
            "url": "https://docs.flexcompute.com/projects/tidy3d/en/v2.12.0/api/mode/sources.html",
            "package": "tidy3d",
            "version": "v2.12.0"
        }
        module.validate_record(record, self.manifest)

    def test_rejects_version_mismatch(self):
        record = {
            "url": "https://docs.flexcompute.com/projects/tidy3d/en/v2.11.0/api/mode/sources.html",
            "package": "tidy3d",
            "version": "v2.11.0"
        }
        with self.assertRaises(ValueError):
            module.validate_record(record, self.manifest)

    def test_rejects_untrusted_host(self):
        record = {
            "url": "https://example.org/projects/tidy3d/en/v2.12.0/api.html",
            "package": "tidy3d",
            "version": "v2.12.0"
        }
        with self.assertRaises(ValueError):
            module.validate_record(record, self.manifest)

    def test_rejects_package_mismatch(self):
        record = {
            "url": "https://docs.flexcompute.com/projects/tidy3d/en/v2.12.0/api.html",
            "package": "other-package",
            "version": "v2.12.0"
        }
        with self.assertRaises(ValueError):
            module.validate_record(record, self.manifest)

    def test_extracts_and_deduplicates_structured_results(self):
        class Result:
            structuredContent = {
                "results": [
                    {"url": "https://docs.flexcompute.com/projects/tidy3d/en/v2.12.0/a.html",
                     "package": "tidy3d", "version": "v2.12.0"},
                    {"url": "https://docs.flexcompute.com/projects/tidy3d/en/v2.12.0/a.html",
                     "package": "tidy3d", "version": "v2.12.0"}
                ]
            }
            content = []
        self.assertEqual(len(module.extract_records(Result())), 1)

    def test_infers_package_from_canonical_project_path_when_omitted(self):
        class Result:
            structuredContent = {
                "results": [{
                    "url": "https://docs.flexcompute.com/projects/tidy3d/en/v2.12.0/api.html",
                    "version": "v2.12.0"
                }]
            }
            content = []
        records = module.extract_records(Result())
        self.assertEqual(records[0]["package"], "tidy3d")

    def test_document_filename_is_deterministic_and_path_safe(self):
        url = "https://docs.flexcompute.com/projects/tidy3d/en/v2.12.0/api/a.html"
        first = module.safe_document_name(url)
        self.assertEqual(first, module.safe_document_name(url))
        self.assertNotIn("/", first)
        self.assertTrue(first.endswith(".txt"))


if __name__ == "__main__":
    unittest.main()
