import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from release_version import resolve

def tag(v, sha="old"):
    return {"name":"v"+v,"commit":{"sha":sha}}

def release(v, draft=False, prerelease=True, sha="old"):
    return {"tag_name":"v"+v,"draft":draft,"prerelease":prerelease,"target_commitish":sha}

class ReleaseVersionTests(unittest.TestCase):
    def test_next_patch(self):
        self.assertEqual(resolve("0.8.0",[tag("0.8.0")],[release("0.8.0")],"new")["version"],"0.8.1")
    def test_numeric_sort(self):
        self.assertEqual(resolve("0.8.0",[tag("0.8.9"),tag("0.8.10")],[],"new")["version"],"0.8.11")
    def test_manual_minor(self):
        self.assertEqual(resolve("0.8.0",[tag("0.8.2")],[],"new","0.9.0")["version"],"0.9.0")
    def test_follow_manual_minor(self):
        self.assertEqual(resolve("0.8.0",[tag("0.9.0")],[release("0.9.0")],"new")["version"],"0.9.1")
    def test_duplicate_commit(self):
        self.assertTrue(resolve("0.8.0",[tag("0.8.1","new")],[release("0.8.1")],"new")["skip"])
    def test_explicit_new_version_same_commit(self):
        self.assertEqual(resolve("0.8.0",[tag("0.8.1","new")],[release("0.8.1")],"new","0.9.0")["version"],"0.9.0")
    def test_manual_rerun(self):
        self.assertTrue(resolve("0.8.0",[tag("0.9.0","new")],[release("0.9.0")],"new","0.9.0")["skip"])
    def test_downgrade_or_reuse(self):
        for v in ("0.8.0","0.8.1","0.7.9"):
            with self.assertRaises(ValueError):
                resolve("0.8.0",[tag("0.8.1")],[],"new",v)
    def test_invalid_versions(self):
        for v in ("081","v0.9.0","0.09.0","1.0.0-beta"):
            with self.assertRaises(ValueError):
                resolve("0.8.0",[],[],"new",v)
    def test_draft_reserves_version(self):
        self.assertEqual(resolve("0.8.0",[],[release("0.8.2",draft=True)],"new")["version"],"0.8.3")
    def test_draft_same_commit_blocks(self):
        with self.assertRaises(ValueError):
            resolve("0.8.0",[],[release("0.8.2",draft=True,sha="new")],"new")
    def test_unpublished_tag_same_commit_blocks(self):
        with self.assertRaises(ValueError):
            resolve("0.8.0",[tag("0.8.2","new")],[],"new")
    def test_pilot_and_stable(self):
        self.assertTrue(resolve("0.8.0",[],[],"new","1.0.0")["prerelease"])
        self.assertFalse(resolve("0.8.0",[],[],"new","1.0.0",True)["prerelease"])
        self.assertFalse(resolve("0.8.0",[tag("1.0.0")],[release("1.0.0",prerelease=False)],"new")["prerelease"])
        with self.assertRaises(ValueError):
            resolve("0.8.0",[],[],"new","0.9.0",True)
