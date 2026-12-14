"""
Unit and regression tests for Week 2 CloudFormation cluster IaC (3x t3.large + 1x t3.medium + DynamoDB),
Learner Lab quota & IAM guardrails, experimental CSV invariants, and visual evidence files.
"""
from __future__ import annotations

import csv
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CFN_W2_PATH = REPO_ROOT / "tuan_2" / "infrastructure" / "week2-cluster.yaml"
CSV_W2_DIR = REPO_ROOT / "tuan_2" / "docs" / "Bao_cao_tuan_2_CSV_24110345_24110348"
CHART_W2_DIR = REPO_ROOT / "tuan_2" / "results" / "charts"
SCREENSHOT_W2_DIR = REPO_ROOT / "tuan_2" / "results" / "screenshots"

VCPU_MAP = {"t3.large": 2, "t3.medium": 2}


class CloudFormationYamlLoader(yaml.SafeLoader):
    pass


def _cfn_tag(loader: yaml.Loader, tag_suffix: str, node: yaml.Node):
    if isinstance(node, yaml.ScalarNode):
        return {f"!{tag_suffix}": loader.construct_scalar(node)}
    if isinstance(node, yaml.SequenceNode):
        return {f"!{tag_suffix}": loader.construct_sequence(node)}
    return {f"!{tag_suffix}": loader.construct_mapping(node)}


for _tag in ("Ref", "Sub", "GetAtt", "Join", "Select", "GetAZs"):
    CloudFormationYamlLoader.add_constructor(f"!{_tag}", lambda l, n, t=_tag: _cfn_tag(l, t, n))


class TestWeek2Cluster(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.template = yaml.load(CFN_W2_PATH.read_text(encoding="utf-8"), Loader=CloudFormationYamlLoader)
        cls.resources = cls.template["Resources"]

    def test_no_iam_created_and_exact_cluster_quota(self) -> None:
        ec2_types = []
        total_vcpu = 0
        total_ebs_gib = 0
        for lid, res in self.resources.items():
            rtype = res["Type"]
            self.assertFalse(rtype.startswith("AWS::IAM::"), f"Forbidden IAM creation in Learner Lab: {lid}")
            if rtype == "AWS::EC2::Instance":
                props = res["Properties"]
                itype = props["InstanceType"]
                ec2_types.append(itype)
                total_vcpu += VCPU_MAP[itype]
                for bdm in props["BlockDeviceMappings"]:
                    self.assertEqual(bdm["Ebs"]["VolumeType"], "gp3")
                    total_ebs_gib += int(bdm["Ebs"]["VolumeSize"])

        self.assertEqual(sorted(ec2_types), ["t3.large", "t3.large", "t3.large", "t3.medium"])
        self.assertLessEqual(total_vcpu, 8)
        self.assertEqual(total_vcpu, 8)
        self.assertLessEqual(total_ebs_gib, 100)
        self.assertEqual(total_ebs_gib, 98)

    def test_dynamodb_table_and_required_tags(self) -> None:
        ddb = self.resources["EventLogTable"]["Properties"]
        self.assertEqual(ddb["BillingMode"], "PAY_PER_REQUEST")
        self.assertTrue(ddb["SSESpecification"]["SSEEnabled"])
        self.assertEqual(
            ddb["KeySchema"],
            [
                {"AttributeName": "pk", "KeyType": "HASH"},
                {"AttributeName": "sk", "KeyType": "RANGE"},
            ],
        )

        required = {"Name", "Project", "Owner", "Environment", "Course", "ManagedBy"}
        for lid in ("EventLogTable", "CassandraNode1", "CassandraNode2", "CassandraNode3", "DriverNode"):
            keys = {t["Key"] for t in self.resources[lid]["Properties"]["Tags"]}
            self.assertTrue(required.issubset(keys), f"Missing tags on {lid}: {required - keys}")

    def test_experimental_benchmark_and_cap_invariants(self) -> None:
        with (CSV_W2_DIR / "week2_benchmark_summary.csv").open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 15)

        for r in rows:
            avail = float(r["availability_pct"])
            if r["phase"] in ("healthy_3_nodes", "baseline_managed"):
                self.assertEqual(avail, 100.0)
                self.assertGreater(float(r["mean_ms"]), 0.0)
            elif r["phase"] == "degraded_2_nodes":
                if r["consistency_level"] in ("ONE", "QUORUM"):
                    self.assertEqual(avail, 100.0)
                elif r["consistency_level"] == "ALL":
                    self.assertEqual(avail, 0.0)
                    self.assertIn("Unavailable", r["notes"])

        with (CSV_W2_DIR / "week2_cassandra_stress_summary.csv").open("r", encoding="utf-8") as f:
            srows = list(csv.DictReader(f))
        self.assertEqual(len(srows), 2)
        for sr in srows:
            self.assertEqual(sr["consistency_level"], "QUORUM")
            self.assertEqual(int(sr["total_errors"]), 0)
            self.assertGreater(int(sr["op_rate_ops_s"]), 1000)

    def test_charts_and_console_screenshots_exist(self) -> None:
        expected_charts = [
            "01_latency_comparison_healthy.png",
            "02_throughput_comparison.png",
            "03_node_failure_availability_cap.png",
            "04_cassandra_stress_quorum.png",
        ]
        for name in expected_charts:
            p = CHART_W2_DIR / name
            self.assertTrue(p.exists() and p.stat().st_size > 1000, f"Missing or empty chart: {name}")

        expected_shots = [
            "01_s3_week2_healthy.jpg",
            "02_s3_week2_degraded.jpg",
            "03_ec2_terminated_4_instances.jpg",
            "04_dynamodb_tables_0.png",
            "05_cfn_week2_delete_complete.png",
            "06_cfn_active_stacks.png",
            "07_aws_cost_explorer.jpg",
            "08_learner_lab_final_cost.png",
        ]
        for name in expected_shots:
            p = SCREENSHOT_W2_DIR / name
            self.assertTrue(p.exists() and p.stat().st_size > 1000, f"Missing or empty screenshot: {name}")

        analysis_doc = REPO_ROOT / "tuan_2" / "docs" / "CONSISTENCY_AND_WORKLOAD_ANALYSIS.md"
        self.assertTrue(analysis_doc.exists() and analysis_doc.stat().st_size > 2000)
        with (CSV_W2_DIR / "week2_workload_consistency_guide.csv").open("r", encoding="utf-8") as f:
            grows = list(csv.DictReader(f))
        self.assertEqual(len(grows), 4)


if __name__ == "__main__":
    unittest.main()
