import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from audit_kirby_overlays import normalize_manifest, pointer_seeds


class OverlayAuditHelpersTest(unittest.TestCase):
    def test_normalizes_legacy_list_manifest(self):
        items = [{"id": 7}]
        digest, result = normalize_manifest(items)
        self.assertIsNone(digest)
        self.assertEqual(result, items)

    def test_normalizes_extractor_manifest(self):
        items = [{"overlay_id": 7}]
        digest, result = normalize_manifest({"rom_sha1": "abc", "overlays": items})
        self.assertEqual(digest, "abc")
        self.assertEqual(result, items)

    def test_rejects_bad_manifest(self):
        with self.assertRaises(ValueError):
            normalize_manifest({"items": []})

    def test_finds_arm_and_thumb_pointer_words(self):
        # 0x02001000 (ARM) and 0x02001021 (Thumb) target [0x02001000, 0x02002000).
        data = bytes.fromhex("00100002 21100002 00100003 ffffffff")
        self.assertEqual(pointer_seeds(data, 0x02001000, 0x02002000),
                         {0x02001000, 0x02001021})

    def test_excludes_values_outside_overlay(self):
        data = bytes.fromhex("00000002 00100003")
        self.assertEqual(pointer_seeds(data, 0x02001000, 0x02002000), set())


if __name__ == "__main__":
    unittest.main()
