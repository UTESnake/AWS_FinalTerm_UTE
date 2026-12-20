"""
Unit and regression tests for Week 3 integration, security hardening (IMDSv2, EBS KMS,
DynamoDB SSE+PITR, Zero-SSH SSM), CloudWatch observability (Unified Agent, Dashboard,
4 Alarms, Log MetricFilter), and self-healing repair CSV invariants.
"""
from __future__ import annotations

import csv
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CFN_W3_PATH = REPO_ROOT / "tuan_3" / "infrastructure" / "week3-monitoring-security.yaml"
CSV_W3_DIR = REPO_ROOT / "tuan_3" / "docs" / "Bao_cao_tuan_3_CSV_24110345_24110348"
CHART_W3_DIR = REPO_ROOT / "tuan_3" / "results" / "charts"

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


class TestWeek3MonitoringSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.template = yaml.load(CFN_W3_PATH.read_text(encoding="utf-8"), Loader=CloudFormationYamlLoader)
        cls.resources = cls.template["Resources"]

    def test_security_hardening_and_quota_in_iac(self) -> None:
        ec2_count = 0
        total_vcpu = 0
        total_ebs = 0
        alarms = 0
        dashboards = 0
        metric_filters = 0

        for lid, res in self.resources.items():
            rtype = res["Type"]
            self.assertFalse(rtype.startswith("AWS::IAM::"), f"Forbidden IAM creation: {lid}")
            if rtype == "AWS::EC2::Instance":
                ec2_count += 1
                props = res["Properties"]
                total_vcpu += VCPU_MAP[props["InstanceType"]]
                self.assertTrue(props.get("Monitoring"), f"Detailed monitoring must be enabled on {lid}")
                meta = props.get("MetadataOptions", {})
                self.assertEqual(meta.get("HttpTokens"), "required", f"IMDSv2 must be enforced on {lid}")
                self.assertEqual(meta.get("HttpPutResponseHopLimit"), 1)
                for bdm in props["BlockDeviceMappings"]:
                    self.assertTrue(bdm["Ebs"].get("Encrypted"), f"EBS volume must be encrypted on {lid}")
                    self.assertEqual(bdm["Ebs"]["VolumeType"], "gp3")
                    total_ebs += int(bdm["Ebs"]["VolumeSize"])
            elif rtype == "AWS::CloudWatch::Alarm":
                alarms += 1
            elif rtype == "AWS::CloudWatch::Dashboard":
                dashboards += 1
            elif rtype == "AWS::Logs::MetricFilter":
                metric_filters += 1

        self.assertEqual(ec2_count, 4)
        self.assertEqual(total_vcpu, 8)
        self.assertEqual(total_ebs, 98)
        self.assertEqual(alarms, 4)
        self.assertEqual(dashboards, 1)
        self.assertEqual(metric_filters, 1)

        ddb = self.resources["EventLogTable"]["Properties"]
        self.assertTrue(ddb["SSESpecification"]["SSEEnabled"])
        self.assertTrue(ddb["PointInTimeRecoverySpecification"]["PointInTimeRecoveryEnabled"])

    def test_live_security_compliance_audit_all_pass(self) -> None:
        with (CSV_W3_DIR / "week3_security_compliance_audit.csv").open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 15)
        for r in rows:
            self.assertEqual(r["status"], "PASS", f"Security control failed: {r}")

    def test_e2e_lifecycle_and_self_healing_invariants(self) -> None:
        with (CSV_W3_DIR / "week3_e2e_integration_summary.csv").open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertGreaterEqual(len(rows), 17)
        for r in rows:
            avail = float(r["availability_pct"])
            if r["stage"] in ("healthy_3_nodes", "healthy_managed", "healed_3_nodes"):
                self.assertEqual(avail, 100.0, f"Expected 100% availability in {r['stage']}: {r}")
                self.assertEqual(int(r["checksum_verified_ops"]), int(r["success_ops"]))
            elif r["stage"] == "degraded_2_nodes":
                if r["consistency_level"] in ("ONE", "QUORUM"):
                    self.assertEqual(avail, 100.0)
                elif r["consistency_level"] == "ALL":
                    self.assertEqual(avail, 0.0)

    def test_cloudwatch_metrics_alarms_and_charts_present(self) -> None:
        with (CSV_W3_DIR / "week3_cloudwatch_metrics.csv").open("r", encoding="utf-8") as f:
            mrows = list(csv.DictReader(f))
        namespaces = {r["namespace"] for r in mrows}
        self.assertTrue({"AWS/EC2", "CassandraDynamoDBLab/Week3", "CassandraDynamoDBLab/SLI"}.issubset(namespaces))

        with (CSV_W3_DIR / "week3_alarms_and_logs_audit.csv").open("r", encoding="utf-8") as f:
            arows = list(csv.DictReader(f))
        ctypes = {r["component_type"] for r in arows}
        self.assertEqual(ctypes, {"CloudWatchAlarm", "CloudWatchDashboard", "CloudWatchLogStream"})

        expected_charts = [
            "01_e2e_lifecycle_latency_and_healing.png",
            "02_cloudwatch_resource_telemetry.png",
            "03_security_hardening_matrix.png",
            "04_stress_under_cloudwatch_agent.png",
            "05_aws_cw_live_cpu_and_credits.png",
            "06_aws_cw_live_agent_memory_and_sli.png",
        ]
        for cname in expected_charts:
            p = CHART_W3_DIR / cname
            self.assertTrue(p.exists() and p.stat().st_size > 1000, f"Missing Week 3 chart: {cname}")

        shot_dir = REPO_ROOT / "tuan_3" / "results" / "screenshots"
        expected_shots = [
            "01_s3_week3_objects.jpg",
            "02_cloudwatch_log_streams.jpg",
            "03_cfn_week3_delete_complete.jpg",
            "04_ec2_week3_terminated.jpg",
            "05_aws_billing_mtd_0_16.jpg",
        ]
        for sname in expected_shots:
            p = shot_dir / sname
            self.assertTrue(p.exists() and p.stat().st_size > 1000, f"Missing Week 3 screenshot: {sname}")


if __name__ == "__main__":
    unittest.main()
