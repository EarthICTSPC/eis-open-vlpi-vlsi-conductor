import copy
import unittest
from pathlib import Path

from validate_tian_ptc_manifest import DEFAULT_MANIFEST, SCHEMA_PATH, load_yaml, validate_manifest
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "validation"))


class ManifestValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.manifest = load_yaml(DEFAULT_MANIFEST)

    def test_current_manifest_is_valid(self):
        self.assertTrue(validate_manifest(self.manifest, self.schema))

    def test_negative_control_rejects_malformed_branch_sha(self):
        corrupted = copy.deepcopy(self.manifest)
        corrupted["workstreams"][2]["head_sha"] = "not-a-git-sha"
        with self.assertRaisesRegex(ValueError, "head_sha"):
            validate_manifest(corrupted, self.schema)

    def test_negative_control_rejects_bytes_without_source_hash(self):
        corrupted = copy.deepcopy(self.manifest)
        source = corrupted["sources"]["supporting_information"]
        source["local_bytes_in_inspected_pcell_branch"] = True
        source["sha256"] = None
        with self.assertRaisesRegex(ValueError, "local bytes are true"):
            validate_manifest(corrupted, self.schema)


if __name__ == "__main__":
    unittest.main()
