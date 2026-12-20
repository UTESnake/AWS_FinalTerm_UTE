<#
.SYNOPSIS
  Week 3 Zero-SSH End-to-End Integration, CloudWatch Observability, Security Audit,
  Chaos Fault-Injection, Self-Healing Repair, and Cleanup Automation Runbook.
#>
param(
    [string]$Region = "us-east-1",
    [string]$FoundationStack = "cassandra-dynamodb-week1",
    [string]$Week3Stack = "cassandra-dynamodb-week3",
    [int]$HealthyOpsCount = 300,
    [int]$DegradedOpsCount = 200,
    [switch]$SkipTeardown
)

$ErrorActionPreference = "Stop"

function Invoke-SsmBash {
    param(
        [string[]]$InstanceIds,
        [string]$Script,
        [int]$TimeoutSeconds = 600
    )
    $b64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($Script))
    $cid = aws ssm send-command --region $Region --instance-ids $InstanceIds `
        --document-name "AWS-RunShellScript" `
        --parameters "commands=[`"echo $b64 | base64 -d | bash`"]" `
        --timeout-seconds $TimeoutSeconds `
        --query "Command.CommandId" --output text
    for ($i = 0; $i -lt ($TimeoutSeconds / 5); $i++) {
        Start-Sleep -Seconds 5
        $done = $true
        foreach ($iid in $InstanceIds) {
            $st = aws ssm get-command-invocation --region $Region --command-id $cid --instance-id $iid --query "Status" --output text 2>$null
            if ($st -notin @("Success", "Failed", "TimedOut", "Cancelled")) { $done = $false }
        }
        if ($done) { break }
    }
    foreach ($iid in $InstanceIds) {
        $inv = aws ssm get-command-invocation --region $Region --command-id $cid --instance-id $iid --output json | ConvertFrom-Json
        if ($inv.Status -ne "Success") {
            throw "SSM command $cid failed on ${iid}: $($inv.StandardErrorContent)"
        }
    }
}

Write-Host "[1/6] Reading Week 1 Foundation & Week 3 Stack Outputs..."
$w1 = aws cloudformation describe-stacks --region $Region --stack-name $FoundationStack --query "Stacks[0].Outputs" --output json | ConvertFrom-Json
$bucket = ($w1 | Where-Object { $_.OutputKey -eq "EvidenceBucketName" }).OutputValue

$w3 = aws cloudformation describe-stacks --region $Region --stack-name $Week3Stack --query "Stacks[0].Outputs" --output json | ConvertFrom-Json
$outMap = @{}
foreach ($o in $w3) { $outMap[$o.OutputKey] = $o.OutputValue }

$n1 = $outMap["Node1Id"]; $ip1 = $outMap["Node1PrivateIp"]
$n2 = $outMap["Node2Id"]; $ip2 = $outMap["Node2PrivateIp"]
$n3 = $outMap["Node3Id"]; $ip3 = $outMap["Node3PrivateIp"]
$drv = $outMap["DriverNodeId"]
$table = $outMap["DynamoDBTableName"]

Write-Host "[2/6] Staging Python Integration & Telemetry Scripts via S3 Gateway Endpoint and Running Stage 1..."
aws s3 cp "$PSScriptRoot\week3_integrated_pipeline.py" "s3://$bucket/week3/scripts/week3_integrated_pipeline.py" --region $Region
aws s3 cp "$PSScriptRoot\collect_week3_telemetry.py" "s3://$bucket/week3/scripts/collect_week3_telemetry.py" --region $Region

$stage1 = @"
set -euxo pipefail
aws s3 cp s3://$bucket/week3/scripts/ /opt/benchmark/ --recursive
python3 /opt/benchmark/week3_integrated_pipeline.py --nodes $ip1,$ip2,$ip3 --table $table --region $Region --stage healthy_3_nodes --count $HealthyOpsCount
/opt/cassandra/tools/bin/cassandra-stress write n=10000 cl=QUORUM -node $ip1,$ip2,$ip3 -schema "replication(strategy=NetworkTopologyStrategy,dc1=3)" -rate threads=16 -log file=/opt/benchmark/w3_stress_write_quorum.log
/opt/cassandra/tools/bin/cassandra-stress read n=10000 cl=QUORUM -node $ip1,$ip2,$ip3 -rate threads=16 -log file=/opt/benchmark/w3_stress_read_quorum.log
"@
Invoke-SsmBash -InstanceIds @($drv) -Script $stage1 -TimeoutSeconds 600

Write-Host "[3/6] Running Stage 2: Automated Chaos Fault-Injection (Stopping Node 3 via SSM) & CloudWatch Alarm Trigger..."
Invoke-SsmBash -InstanceIds @($n3) -Script "systemctl stop cassandra" -TimeoutSeconds 60
Start-Sleep -Seconds 25
Invoke-SsmBash -InstanceIds @($drv) -Script "python3 /opt/benchmark/week3_integrated_pipeline.py --nodes $ip1,$ip2 --table $table --region $Region --stage degraded_2_nodes --count $DegradedOpsCount" -TimeoutSeconds 300
Start-Sleep -Seconds 75

Write-Host "[4/6] Running Stage 3: Self-Healing Recovery (Restarting Node 3 + nodetool repair) & Live Security/CloudWatch Audit..."
Invoke-SsmBash -InstanceIds @($n3) -Script "systemctl start cassandra" -TimeoutSeconds 120
Start-Sleep -Seconds 30
Invoke-SsmBash -InstanceIds @($n1) -Script "/opt/cassandra/bin/nodetool repair -pr eventlog" -TimeoutSeconds 180

$stage3 = @"
set -euxo pipefail
python3 /opt/benchmark/collect_week3_telemetry.py --region $Region --bucket $bucket --node1-id $n1 --node2-id $n2 --node3-id $n3 --driver-id $drv
python3 /opt/benchmark/week3_integrated_pipeline.py --nodes $ip1,$ip2,$ip3 --table $table --region $Region --stage healed_3_nodes --count 100
aws s3 cp /opt/benchmark/ s3://$bucket/week3/ --recursive
"@
Invoke-SsmBash -InstanceIds @($drv) -Script $stage3 -TimeoutSeconds 300

Write-Host "[5/6] Syncing Verified Week 3 Evidence from S3..."
aws s3 sync "s3://$bucket/week3/" "$PSScriptRoot\..\results\raw_s3\" --region $Region

if (-not $SkipTeardown) {
    Write-Host "[6/6] Tearing down billable Week 3 CloudFormation stack ($Week3Stack)..."
    aws cloudformation delete-stack --region $Region --stack-name $Week3Stack
    aws cloudformation wait stack-delete-complete --region $Region --stack-name $Week3Stack
}
