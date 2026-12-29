<#
.SYNOPSIS
  Week 4 Overall End-to-End Acceptance Test, Cost-Optimized Stack Verification,
  CAP Regression, FinOps Cost Audit, and Full Resource Cleanup Runbook.
#>
param(
    [string]$Region = "us-east-1",
    [string]$FoundationStack = "cassandra-dynamodb-week1",
    [string]$Week4Stack = "cassandra-dynamodb-week4",
    [int]$ApacheEventCount = 1000,
    [int]$CapOpsCount = 100,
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
        if ($inv.StandardOutputContent) { Write-Host $inv.StandardOutputContent }
    }
}

Write-Host "[1/6] Reading Foundation & Week 4 Cost-Optimized Stack Outputs..."
$w1 = aws cloudformation describe-stacks --region $Region --stack-name $FoundationStack --query "Stacks[0].Outputs" --output json | ConvertFrom-Json
$bucket = ($w1 | Where-Object { $_.OutputKey -eq "EvidenceBucketName" }).OutputValue

$w4 = aws cloudformation describe-stacks --region $Region --stack-name $Week4Stack --query "Stacks[0].Outputs" --output json | ConvertFrom-Json
$outMap = @{}
foreach ($o in $w4) { $outMap[$o.OutputKey] = $o.OutputValue }

$n1 = $outMap["Node1Id"]; $ip1 = $outMap["Node1PrivateIp"]
$n2 = $outMap["Node2Id"]; $ip2 = $outMap["Node2PrivateIp"]
$n3 = $outMap["Node3Id"]; $ip3 = $outMap["Node3PrivateIp"]
$drv = $outMap["DriverNodeId"]
$table = $outMap["DynamoDBTableName"]

Write-Host "[2/6] Uploading Week 4 Overall Test Suite to S3 and Running AP1-AP4 + LogHub Apache Acceptance..."
aws s3 cp "$PSScriptRoot\week4_overall_test.py" "s3://$bucket/week4/scripts/week4_overall_test.py" --region $Region

$stage1 = @"
set -euxo pipefail
aws s3 cp s3://$bucket/week4/scripts/week4_overall_test.py /opt/benchmark/week4_overall_test.py
python3 /opt/benchmark/week4_overall_test.py --nodes $ip1,$ip2,$ip3 --table $table --region $Region --mode acceptance --count $ApacheEventCount
python3 /opt/benchmark/week4_overall_test.py --nodes $ip1,$ip2,$ip3 --table $table --region $Region --mode cap --stage healthy_3_nodes --count $CapOpsCount
"@
Invoke-SsmBash -InstanceIds @($drv) -Script $stage1 -TimeoutSeconds 600

Write-Host "[3/6] Running Stage 2: CAP Fault-Tolerance Acceptance (Stopping Node 3 via SSM)..."
Invoke-SsmBash -InstanceIds @($n3) -Script "systemctl stop cassandra" -TimeoutSeconds 60
Start-Sleep -Seconds 25
Invoke-SsmBash -InstanceIds @($drv) -Script "python3 /opt/benchmark/week4_overall_test.py --nodes $ip1,$ip2 --table $table --region $Region --mode cap --stage degraded_2_nodes --count $CapOpsCount" -TimeoutSeconds 300

Write-Host "[4/6] Running Stage 3: Recovery (Restarting Node 3 + nodetool repair -pr) & Syncing to S3..."
Invoke-SsmBash -InstanceIds @($n3) -Script "systemctl start cassandra" -TimeoutSeconds 120
Start-Sleep -Seconds 30
Invoke-SsmBash -InstanceIds @($n1) -Script "/opt/cassandra/bin/nodetool repair -pr eventlog; /opt/cassandra/bin/nodetool status" -TimeoutSeconds 180
Invoke-SsmBash -InstanceIds @($drv) -Script "python3 /opt/benchmark/week4_overall_test.py --nodes $ip1,$ip2,$ip3 --table $table --region $Region --mode cap --stage healed_3_nodes --count $CapOpsCount; aws s3 cp /opt/benchmark/ s3://$bucket/week4/ --recursive" -TimeoutSeconds 300

Write-Host "[5/6] Downloading Week 4 S3 Evidence Locally..."
aws s3 sync "s3://$bucket/week4/" "$PSScriptRoot\..\results\raw_s3\" --region $Region

if (-not $SkipTeardown) {
    Write-Host "[6/6] Tearing Down Billable Week 4 Stack ($Week4Stack) & Verifying Zero-Leak Cleanup..."
    aws cloudformation delete-stack --region $Region --stack-name $Week4Stack
    aws cloudformation wait stack-delete-complete --region $Region --stack-name $Week4Stack
    python "$PSScriptRoot\collect_week4_finops.py" --region $Region
}
