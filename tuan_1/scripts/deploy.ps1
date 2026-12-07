[CmdletBinding()]
param(
    [ValidateSet('us-east-1', 'us-west-2')]
    [string]$Region = 'us-east-1',

    [ValidatePattern('^[a-z][a-z0-9-]{2,31}$')]
    [string]$ProjectName = 'cassandra-dynamodb-lab',

    [ValidatePattern('^[A-Za-z0-9._@-]{2,64}$')]
    [string]$Owner = '24110345-24110348',

    [string]$StackName = 'cassandra-dynamodb-week1',
    [string]$LabRoleName = 'LabRole',
    [string]$LabInstanceProfileName = 'LabInstanceProfile',
    [switch]$SkipVerification
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$templatePath = Join-Path $repoRoot 'tuan_1\infrastructure\week1-foundation.yaml'
$templateUri = 'file://' + ($templatePath -replace '\\', '/')

function Invoke-AwsJson {
    param([Parameter(Mandatory)][string[]]$Arguments)

    $result = & aws @Arguments 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw ($result -join [Environment]::NewLine)
    }
    return (($result -join [Environment]::NewLine) | ConvertFrom-Json)
}

Write-Host "Checking AWS session in $Region..."
$identity = Invoke-AwsJson -Arguments @('sts', 'get-caller-identity', '--region', $Region, '--output', 'json')
Write-Host "Account: $($identity.Account)"
Write-Host "Principal: $($identity.Arn)"

foreach ($iamCheck in @(
    @{ Label = 'role'; Command = @('iam', 'get-role', '--role-name', $LabRoleName, '--output', 'json') },
    @{ Label = 'instance profile'; Command = @('iam', 'get-instance-profile', '--instance-profile-name', $LabInstanceProfileName, '--output', 'json') }
)) {
    $null = Invoke-AwsJson -Arguments $iamCheck.Command
    Write-Host "Found Learner Lab $($iamCheck.Label)."
}

Write-Host 'Validating CloudFormation template...'
$null = Invoke-AwsJson -Arguments @(
    'cloudformation', 'validate-template',
    '--template-body', $templateUri,
    '--region', $Region,
    '--output', 'json'
)

Write-Host "Deploying stack $StackName..."
$deployArguments = @(
    'cloudformation', 'deploy',
    '--template-file', $templatePath,
    '--stack-name', $StackName,
    '--region', $Region,
    '--no-fail-on-empty-changeset',
    '--parameter-overrides',
    "ProjectName=$ProjectName",
    "Owner=$Owner",
    'Environment=lab',
    "LabRoleName=$LabRoleName",
    "LabInstanceProfileName=$LabInstanceProfileName",
    '--tags',
    "Project=$ProjectName",
    "Owner=$Owner",
    'Environment=lab',
    'Course=CloudComputing',
    'ManagedBy=CloudFormation'
)

& aws @deployArguments
if ($LASTEXITCODE -ne 0) {
    throw "CloudFormation deployment failed with exit code $LASTEXITCODE."
}

$stack = Invoke-AwsJson -Arguments @(
    'cloudformation', 'describe-stacks',
    '--stack-name', $StackName,
    '--region', $Region,
    '--output', 'json'
)

Write-Host "Stack status: $($stack.Stacks[0].StackStatus)"
$stack.Stacks[0].Outputs |
    Sort-Object OutputKey |
    Format-Table OutputKey, OutputValue -AutoSize

if (-not $SkipVerification) {
    & (Join-Path $PSScriptRoot 'verify.ps1') -Region $Region -StackName $StackName
    if ($LASTEXITCODE -ne 0) {
        throw 'Post-deployment verification failed.'
    }
}
