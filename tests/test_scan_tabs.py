"""Tests for select_scan_tabs: which tabs scan_stash_tabs reads.

Run from the repo root:  python -m unittest discover -s tests
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stash_cache import select_scan_tabs  # noqa: E402

TABS = [
    {"i": 0, "n": "_dump"},
    {"i": 1, "n": "Temp"},
    {"i": 2, "n": "_sell"},
    {"i": 3, "n": "Currency"},
]


def names(tabs):
    return [t["n"] for t in tabs]


class SelectScanTabs(unittest.TestCase):
    def test_default_is_underscore_tabs(self):
        tabs, missing = select_scan_tabs(TABS)
        self.assertEqual(names(tabs), ["_dump", "_sell"])
        self.assertEqual(missing, [])

    def test_empty_list_falls_back_to_default(self):
        self.assertEqual(names(select_scan_tabs(TABS, [])[0]), ["_dump", "_sell"])

    def test_named_tabs_case_insensitive_in_given_order(self):
        tabs, missing = select_scan_tabs(TABS, ["temp", " CURRENCY "])
        self.assertEqual(names(tabs), ["Temp", "Currency"])
        self.assertEqual(missing, [])

    def test_unknown_names_reported(self):
        tabs, missing = select_scan_tabs(TABS, ["Temp", "Nope"])
        self.assertEqual(names(tabs), ["Temp"])
        self.assertEqual(missing, ["Nope"])

    def test_duplicates_scanned_once(self):
        self.assertEqual(names(select_scan_tabs(TABS, ["Temp", "TEMP"])[0]), ["Temp"])

    def test_tabs_sharing_a_name_are_all_scanned(self):
        tabs = TABS + [{"i": 4, "n": "temp"}]
        chosen, missing = select_scan_tabs(tabs, ["Temp"])
        self.assertEqual([t["i"] for t in chosen], [1, 4])
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
