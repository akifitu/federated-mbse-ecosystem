"""Regression tests for the federated ecosystem."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from federated_ecosystem.cli import run
from federated_ecosystem.data import load_hubs
from federated_ecosystem.validate import analyze_hubs


MANIFEST = ROOT / "data" / "ecosystem_hubs.json"


class EcosystemTests(unittest.TestCase):
    def test_clean_manifest_passes_when_hubs_exist(self) -> None:
        result = analyze_hubs(load_hubs(MANIFEST), ROOT)
        self.assertEqual(result.errors, [])
        self.assertEqual(result.summary["direct_hub_count"], 3)
        self.assertEqual(result.summary["descendant_node_count"], 9)

    def test_missing_hub_field_is_detected(self) -> None:
        hubs = load_hubs(MANIFEST)
        hubs[0].pop("repo_name")
        result = analyze_hubs(hubs, ROOT)
        self.assertTrue(any("missing required fields" in item for item in result.errors))

    def test_cli_exports_reports(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            exit_code = run(["build", "--manifest", str(MANIFEST), "--repo-root", str(ROOT), "--export-dir", temp_dir])
            self.assertEqual(exit_code, 0)
            export_dir = Path(temp_dir)
            self.assertTrue((export_dir / "ecosystem-summary.md").exists())
            self.assertTrue((export_dir / "hub-inventory.csv").exists())
            self.assertTrue((export_dir / "topology-inventory.csv").exists())
            self.assertTrue((export_dir / "ecosystem-dashboard.html").exists())


if __name__ == "__main__":
    unittest.main()
