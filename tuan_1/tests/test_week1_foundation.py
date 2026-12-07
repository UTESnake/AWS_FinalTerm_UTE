"""
Unit and regression tests for Week 1 CloudFormation IaC, security guardrails,
query-driven schemas (Cassandra CQL & DynamoDB), RF=3 quorum math, and quotas.
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CFN_PATH = REPO_ROOT / "tuan_1" / "infrastructure" / "week1-foundation.yaml"
CQL_PATH = REPO_ROOT / "tuan_1" / "infrastructure" / "cassandra-schema.cql"
DDB_PATH = REPO_ROOT / "tuan_1" / "infrastructure" / "dynamodb-eventlog-schema.json"
CSV_DIR = REPO_ROOT / "tuan_1" / "docs" / "Bao_cao_tuan_1_CSV_24110345_24110348"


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


class TestWeek1Foundation(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.template = yaml.load(CFN_PATH.read_text(encoding="utf-8"), Loader=CloudFormationYamlLoader)
        cls.resources = cls.template["Resources"]

    def test_no_iam_or_ec2_created_in_week1(self) -> None:
        for lid, res in self.resources.items():
            rtype = res["Type"]
            self.assertFalse(rtype.startswith("AWS::IAM::"), f"Forbidden IAM creation in Learner Lab: {lid} ({rtype})")
            self.assertNotEqual(rtype, "AWS::EC2::Instance", f"Week 1 must not launch billable EC2: {lid}")
        self.assertEqual(len(self.resources), 19)

    def test_team_owner_parameter_default(self) -> None:
        owner_default = self.template["Parameters"]["Owner"]["Default"]
        self.assertEqual(owner_default, "24110345-24110348")

    def test_three_subnets_across_three_azs(self) -> None:
        az_indices = set()
        for lid in ("PublicSubnetA", "PublicSubnetB", "PublicSubnetC"):
            sel = self.resources[lid]["Properties"]["AvailabilityZone"]["!Select"]
            az_indices.add(int(sel[0]))
        self.assertEqual(az_indices, {0, 1, 2})

    def test_security_groups_have_zero_public_ingress(self) -> None:
        for lid, res in self.resources.items():
            if res["Type"] in ("AWS::EC2::SecurityGroup", "AWS::EC2::SecurityGroupIngress"):
                props = res.get("Properties", {})
                self.assertNotIn("CidrIp", props, f"Public CIDR ingress forbidden on {lid}")
                self.assertNotIn("SecurityGroupIngress", props, f"Inline ingress should use SG-to-SG rules: {lid}")
        cql_rule = self.resources["CassandraCqlIngress"]["Properties"]
        self.assertEqual((cql_rule["FromPort"], cql_rule["ToPort"]), (9042, 9042))
        self.assertEqual(cql_rule["SourceSecurityGroupId"], {"!Ref": "ApplicationSecurityGroup"})

    def test_s3_bucket_hardening(self) -> None:
        bprops = self.resources["EvidenceBucket"]["Properties"]
        sse = bprops["BucketEncryption"]["ServerSideEncryptionConfiguration"][0]["ServerSideEncryptionByDefault"]["SSEAlgorithm"]
        self.assertEqual(sse, "AES256")
        self.assertEqual(bprops["VersioningConfiguration"]["Status"], "Enabled")
        bpa = bprops["PublicAccessBlockConfiguration"]
        for flag in ("BlockPublicAcls", "BlockPublicPolicy", "IgnorePublicAcls", "RestrictPublicBuckets"):
            self.assertTrue(bpa[flag])
        stmt = self.resources["EvidenceBucketPolicy"]["Properties"]["PolicyDocument"]["Statement"][0]
        self.assertEqual(stmt["Effect"], "Deny")
        self.assertFalse(stmt["Condition"]["Bool"]["aws:SecureTransport"])

    def test_required_tags_on_all_taggable_resources(self) -> None:
        required = {"Name", "Project", "Owner", "Environment", "Course", "ManagedBy"}
        taggable_lids = [
            "ProjectVpc",
            "InternetGateway",
            "PublicRouteTable",
            "PublicSubnetA",
            "PublicSubnetB",
            "PublicSubnetC",
            "CassandraSecurityGroup",
            "ApplicationSecurityGroup",
            "EvidenceBucket",
            "S3GatewayEndpoint",
            "ProjectLogGroup",
        ]
        for lid in taggable_lids:
            keys = {t["Key"] for t in self.resources[lid]["Properties"]["Tags"]}
            self.assertTrue(required.issubset(keys), f"Missing required tags on {lid}: {required - keys}")

    def test_cassandra_and_dynamodb_schemas_match_access_patterns(self) -> None:
        cql = CQL_PATH.read_text(encoding="utf-8")
        self.assertIn("NetworkTopologyStrategy", cql)
        self.assertIn("'dc1': 3", cql)
        self.assertIn("PRIMARY KEY ((tenant_id, stream_id, event_date), event_time, event_id)", cql)
        self.assertIn("TimeWindowCompactionStrategy", cql)

        ddb = json.loads(DDB_PATH.read_text(encoding="utf-8"))
        self.assertEqual(ddb["KeySchema"], [
            {"AttributeName": "pk", "KeyType": "HASH"},
            {"AttributeName": "sk", "KeyType": "RANGE"},
        ])
        tag_map = {t["Key"]: t["Value"] for t in ddb["Tags"]}
        self.assertEqual(tag_map["Owner"], "24110345-24110348")

    def test_quota_and_quorum_csv_invariants(self) -> None:
        with (CSV_DIR / "resource_quota_and_capacity.csv").open("r", encoding="utf-8") as f:
            qrows = list(csv.DictReader(f))
        planned = next(r for r in qrows if r["component"] == "TOTAL_PLANNED_WEEK2_CLUSTER")
        self.assertLessEqual(int(planned["instance_count"]), 9)
        self.assertLessEqual(int(planned["vcpu_total"]), 8)
        self.assertLessEqual(int(planned["ebs_gib_total"]), 100)
        self.assertEqual((int(planned["instance_count"]), int(planned["vcpu_total"]), int(planned["ebs_gib_total"])), (4, 8, 98))

        with (CSV_DIR / "consistency_quorum_matrix.csv").open("r", encoding="utf-8") as f:
            crows = list(csv.DictReader(f))
        for r in crows:
            if r["engine"].startswith("Apache Cassandra"):
                alive = int(r["alive_replicas"])
                w = int(r["required_write_acks"])
                rd = int(r["required_read_acks"])
                self.assertEqual(r["strong_overlap_w_plus_r_gt_n"].startswith("Yes"), (w + rd) > 3)
                if w > alive:
                    self.assertIn("0%", r["expected_write_availability"])
                else:
                    self.assertIn("100%", r["expected_write_availability"])

    def test_repository_audit_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "tuan_1" / "scripts" / "repository_audit.py"), "--check"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, msg=f"Audit failed:\n{proc.stderr}\n{proc.stdout}")


if __name__ == "__main__":
    unittest.main()
