import csv
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
W4_DIR = REPO_ROOT / "tuan_4"
CSV_DIR = W4_DIR / "docs" / "Bao_cao_tuan_4_CSV_24110345_24110348"
TEMPLATE_PATH = W4_DIR / "infrastructure" / "week4-cost-optimized.yaml"


class CfnLoader(yaml.SafeLoader):
    pass


for tag in ("!Ref", "!Sub", "!GetAtt", "!Join", "!Select", "!Split", "!If", "!Equals", "!Base64"):
    CfnLoader.add_constructor(tag, lambda loader, node: loader.construct_scalar(node) if isinstance(node, yaml.ScalarNode) else loader.construct_sequence(node))


class TestWeek4AcceptanceAndFinOps(unittest.TestCase):
    def test_week4_template_cost_optimizations(self):
        data = yaml.load(TEMPLATE_PATH.read_text(encoding="utf-8"), Loader=CfnLoader)
        res = data["Resources"]
        # 1. DynamoDB TTL + SSE + PITR enabled
        ddb_props = res["EventLogTable"]["Properties"]
        self.assertTrue(ddb_props["TimeToLiveSpecification"]["Enabled"])
        self.assertEqual(ddb_props["TimeToLiveSpecification"]["AttributeName"], "ttl_epoch")
        self.assertTrue(ddb_props["SSESpecification"]["SSEEnabled"])
        self.assertTrue(ddb_props["PointInTimeRecoverySpecification"]["PointInTimeRecoveryEnabled"])

        # 2. Right-sized EBS gp3 (3x20 + 8 = 68 GiB <= 100 GiB) & Basic Monitoring + IMDSv2
        total_ebs = 0
        for name in ("CassandraNode1", "CassandraNode2", "CassandraNode3", "DriverNode"):
            props = res[name]["Properties"]
            self.assertFalse(props["Monitoring"], f"{name} should use Basic Monitoring ($0)")
            self.assertEqual(props["MetadataOptions"]["HttpTokens"], "required")
            ebs = props["BlockDeviceMappings"][0]["Ebs"]
            self.assertTrue(ebs["Encrypted"])
            total_ebs += int(ebs["VolumeSize"])
        self.assertEqual(total_ebs, 68)

    def test_week4_access_patterns_and_cap_csvs(self):
        ap_csv = CSV_DIR / "week4_access_patterns_acceptance.csv"
        self.assertTrue(ap_csv.exists(), "Missing week4_access_patterns_acceptance.csv")
        with ap_csv.open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 8)
        for r in rows:
            self.assertEqual(float(r["pass_rate_pct"]), 100.0)

        cap_csv = CSV_DIR / "week4_cap_regression_summary.csv"
        self.assertTrue(cap_csv.exists(), "Missing week4_cap_regression_summary.csv")
        with cap_csv.open("r", encoding="utf-8") as f:
            cap_rows = list(csv.DictReader(f))
        self.assertEqual(len(cap_rows), 18)
        degraded_quorum = [r for r in cap_rows if r["stage"] == "degraded_2_nodes" and r["consistency_level"] == "QUORUM"]
        degraded_all = [r for r in cap_rows if r["stage"] == "degraded_2_nodes" and r["consistency_level"] == "ALL"]
        healed_all = [r for r in cap_rows if r["stage"] == "healed_3_nodes" and r["consistency_level"] == "ALL"]
        self.assertTrue(all(float(r["availability_pct"]) == 100.0 for r in degraded_quorum))
        self.assertTrue(all(float(r["availability_pct"]) == 0.0 for r in degraded_all))
        self.assertTrue(all(float(r["availability_pct"]) == 100.0 for r in healed_all))

    def test_week4_finops_and_cleanup_zero_leak(self):
        cleanup_csv = CSV_DIR / "week4_cleanup_verification.csv"
        self.assertTrue(cleanup_csv.exists(), "Missing week4_cleanup_verification.csv")
        with cleanup_csv.open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(r["status"] == "PASS" for r in rows))

        tco_csv = CSV_DIR / "week4_tco_breakeven_model.csv"
        self.assertTrue(tco_csv.exists(), "Missing week4_tco_breakeven_model.csv")
        with tco_csv.open("r", encoding="utf-8") as f:
            tco_rows = list(csv.DictReader(f))
        self.assertGreaterEqual(len(tco_rows), 8)
        self.assertEqual(tco_rows[0]["cheapest_option"], "DynamoDB_Provisioned")
        self.assertEqual(tco_rows[-1]["cheapest_option"], "Cassandra_m6i_1YrSP")


if __name__ == "__main__":
    unittest.main()
