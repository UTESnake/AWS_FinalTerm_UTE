[CmdletBinding()]
param(
    [ValidateSet('us-east-1', 'us-west-2')]
    [string]$Region = 'us-east-1',
    [string]$StackName = 'cassandra-dynamodb-week1',
    [switch]$ConfirmCleanup
)

$ErrorActionPreference = 'Stop'
if (-not $ConfirmCleanup) {
    throw 'Cleanup is destructive. Re-run with -ConfirmCleanup after checking the stack name and Region.'
}

function Invoke-AwsJson {
    param([Parameter(Mandatory)][string[]]$Arguments)
    $result = & aws @Arguments 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw ($result -join [Environment]::NewLine)
    }
    return (($result -join [Environment]::NewLine) | ConvertFrom-Json)
}

$stackResponse = Invoke-AwsJson -Arguments @(
    'cloudformation', 'describe-stacks', '--stack-name', $StackName,
    '--region', $Region, '--output', 'json'
)
$bucketName = ($stackResponse.Stacks[0].Outputs | Where-Object OutputKey -eq 'EvidenceBucketName').OutputValue

Write-Host "Removing all versions and delete markers from $bucketName..."
do {
    $listed = Invoke-AwsJson -Arguments @(
        's3api', 'list-object-versions', '--bucket', $bucketName,
        '--region', $Region, '--max-items', '1000', '--output', 'json'
    )
    $objects = @()
    $objects += @($listed.Versions | ForEach-Object { @{ Key = $_.Key; VersionId = $_.VersionId } })
    $objects += @($listed.DeleteMarkers | ForEach-Object { @{ Key = $_.Key; VersionId = $_.VersionId } })

    if ($objects.Count -gt 0) {
        $payloadPath = Join-Path ([System.IO.Path]::GetTempPath()) "delete-$([guid]::NewGuid().ToString('N')).json"
        @{ Objects = $objects; Quiet = $true } | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $payloadPath -Encoding ascii
        $payloadUri = 'file://' + ($payloadPath -replace '\\', '/')
        & aws s3api delete-objects --bucket $bucketName --delete $payloadUri --region $Region --output json | Out-Null
        if ($LASTEXITCODE -ne 0) {
            throw 'Could not empty the versioned evidence bucket.'
        }
        Remove-Item -LiteralPath $payloadPath -Force
    }
} while ($objects.Count -gt 0)

Write-Host "Deleting stack $StackName..."
& aws cloudformation delete-stack --stack-name $StackName --region $Region
if ($LASTEXITCODE -ne 0) {
    throw 'CloudFormation delete-stack request failed.'
}
& aws cloudformation wait stack-delete-complete --stack-name $StackName --region $Region
if ($LASTEXITCODE -ne 0) {
    throw 'Timed out or failed while waiting for stack deletion.'
}
Write-Host 'Cleanup complete.'
