"""
Unit tests for file_integrity_monitor.py
Run with: python -m unittest test_file_integrity_monitor.py
"""

import os
import shutil
import tempfile
import unittest

from file_integrity_monitor import compute_file_hash, scan_directory, compare_snapshots


class TestFileIntegrityMonitor(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.file_a = os.path.join(self.test_dir, "a.txt")
        self.file_b = os.path.join(self.test_dir, "b.txt")
        with open(self.file_a, "w") as f:
            f.write("hello world")
        with open(self.file_b, "w") as f:
            f.write("unchanged content")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_compute_file_hash_is_consistent(self):
        hash1 = compute_file_hash(self.file_a)
        hash2 = compute_file_hash(self.file_a)
        self.assertEqual(hash1, hash2)
        self.assertEqual(len(hash1), 64)  # SHA-256 hex digest length

    def test_compute_file_hash_changes_on_edit(self):
        original_hash = compute_file_hash(self.file_a)
        with open(self.file_a, "a") as f:
            f.write(" - modified")
        new_hash = compute_file_hash(self.file_a)
        self.assertNotEqual(original_hash, new_hash)

    def test_scan_directory_finds_all_files(self):
        snapshot = scan_directory(self.test_dir)
        self.assertEqual(len(snapshot), 2)
        self.assertIn(self.file_a, snapshot)
        self.assertIn(self.file_b, snapshot)

    def test_compare_snapshots_detects_modification(self):
        baseline = scan_directory(self.test_dir)
        with open(self.file_a, "a") as f:
            f.write(" - modified")
        current = scan_directory(self.test_dir)

        changes = compare_snapshots(baseline, current)
        self.assertIn(self.file_a, changes["modified"])
        self.assertEqual(len(changes["added"]), 0)
        self.assertEqual(len(changes["removed"]), 0)

    def test_compare_snapshots_detects_addition(self):
        baseline = scan_directory(self.test_dir)
        new_file = os.path.join(self.test_dir, "c.txt")
        with open(new_file, "w") as f:
            f.write("new file")
        current = scan_directory(self.test_dir)

        changes = compare_snapshots(baseline, current)
        self.assertIn(new_file, changes["added"])

    def test_compare_snapshots_detects_removal(self):
        baseline = scan_directory(self.test_dir)
        os.remove(self.file_b)
        current = scan_directory(self.test_dir)

        changes = compare_snapshots(baseline, current)
        self.assertIn(self.file_b, changes["removed"])

    def test_compare_snapshots_no_changes(self):
        baseline = scan_directory(self.test_dir)
        current = scan_directory(self.test_dir)
        changes = compare_snapshots(baseline, current)
        self.assertEqual(len(changes["added"]), 0)
        self.assertEqual(len(changes["removed"]), 0)
        self.assertEqual(len(changes["modified"]), 0)


if __name__ == "__main__":
    unittest.main()
