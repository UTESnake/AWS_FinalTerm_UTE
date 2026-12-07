[CmdletBinding()]
param(
    [ValidateSet('us-east-1', 'us-west-2')]
    [string]$Region = 'us-east-1',
    [string]$StackName = 'cassandra-dynamodb-week1',
    [string]$EvidencePath
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not $EvidencePath) {
    $EvidencePath = Join-Path $repoRoot 'tuan_1\results\week1-live-verification.json'
}

function Invoke-AwsJson {
    param([Parameter(Mandatory)][string[]]$Arguments)

    $result = & aws @Arguments 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw ($result -join [Environment]::NewLine)
    }
    return (($result -join [Environment]::NewLine) | ConvertFrom-Json)
}

$checks = [System.Collections.Generic.List[object]]::new()
function Add-Check {
    param([string]$Name, [bool]$Passed, [string]$Details)
    $checks.Add([ordered]@{ name = $Name; passed = $Passed; details = $Details })
    $label = if ($Passed) { 'PASS' } else { 'FAIL' }
    Write-Host "[$label] $Name - $Details"
}

$identity = Invoke-AwsJson -Arguments @('sts', 'get-caller-identity', '--region', $Region, '--output', 'json')
$stackResponse = Invoke-AwsJson -Arguments @(
    'cloudformation', 'describe-stacks', '--stack-name', $StackName,
    '--region', $Region, '--output', 'json'
)
$resourcesResponse = Invoke-AwsJson -Arguments @(
    'cloudformation', 'list-stack-resources', '--stack-name', $StackName,
    '--region', $Region, '--output', 'json'
)
$stack = $stackResponse.Stacks[0]

$outputs = [ordered]@{}
foreach ($output in $stack.Outputs) {
    $outputs[$output.OutputKey] = $output.OutputValue
}

Add-Check 'Stack state' ($stack.StackStatus -in @('CREATE_COMPLETE', 'UPDATE_COMPLETE')) $stack.StackStatus

$vpc = Invoke-AwsJson -Arguments @(
    'ec2', 'describe-vpcs', '--vpc-ids', $outputs.VpcId,
    '--region', $Region, '--output', 'json'
)
$vpcProjectTag = ($vpc.Vpcs[0].Tags | Where-Object Key -eq 'Project').Value
$stackProjectTag = ($stack.Tags | Where-Object Key -eq 'Project').Value
Add-Check 'VPC tag' ($vpcProjectTag -eq $stackProjectTag) "Project=$vpcProjectTag"

$subnetIds = @($outputs.PublicSubnetIds -split ',')
$subnets = Invoke-AwsJson -Arguments (@(
    'ec2', 'describe-subnets', '--subnet-ids'
) + $subnetIds + @('--region', $Region, '--output', 'json'))
$availabilityZones = @($subnets.Subnets | Select-Object -ExpandProperty AvailabilityZone -Unique)
Add-Check 'Three subnets' ($subnets.Subnets.Count -eq 3) "$($subnets.Subnets.Count) subnets"
Add-Check 'Three availability zones' ($availabilityZones.Count -eq 3) ($availabilityZones -join ', ')

$securityGroups = Invoke-AwsJson -Arguments @(
    'ec2', 'describe-security-groups', '--group-ids',
    $outputs.CassandraSecurityGroupId, $outputs.ApplicationSecurityGroupId,
    '--region', $Region, '--output', 'json'
)
$cassandraGroup = $securityGroups.SecurityGroups | Where-Object GroupId -eq $outputs.CassandraSecurityGroupId
$cqlRule = $cassandraGroup.IpPermissions | Where-Object {
    $_.IpProtocol -eq 'tcp' -and $_.FromPort -eq 9042 -and $_.ToPort -eq 9042
}
$hasPublicIngress = @($securityGroups.SecurityGroups.IpPermissions.IpRanges | Where-Object CidrIp -eq '0.0.0.0/0').Count -gt 0
$cqlSourceGroups = @($cqlRule.UserIdGroupPairs | Select-Object -ExpandProperty GroupId)
Add-Check 'CQL restricted to application group' ($cqlSourceGroups -contains $outputs.ApplicationSecurityGroupId) ($cqlSourceGroups -join ', ')
Add-Check 'No public inbound rule' (-not $hasPublicIngress) 'no 0.0.0.0/0 ingress'

$bucketName = $outputs.EvidenceBucketName
$encryption = Invoke-AwsJson -Arguments @(
    's3api', 'get-bucket-encryption', '--bucket', $bucketName,
    '--region', $Region, '--output', 'json'
)
$publicAccess = Invoke-AwsJson -Arguments @(
    's3api', 'get-public-access-block', '--bucket', $bucketName,
    '--region', $Region, '--output', 'json'
)
$versioning = Invoke-AwsJson -Arguments @(
    's3api', 'get-bucket-versioning', '--bucket', $bucketName,
    '--region', $Region, '--output', 'json'
)
$algorithm = $encryption.ServerSideEncryptionConfiguration.Rules[0].ApplyServerSideEncryptionByDefault.SSEAlgorithm
$block = $publicAccess.PublicAccessBlockConfiguration
$allPublicAccessBlocked = $block.BlockPublicAcls -and $block.IgnorePublicAcls -and $block.BlockPublicPolicy -and $block.RestrictPublicBuckets
Add-Check 'S3 encryption' ($algorithm -eq 'AES256') "SSEAlgorithm=$algorithm"
Add-Check 'S3 versioning' ($versioning.Status -eq 'Enabled') "Status=$($versioning.Status)"
Add-Check 'S3 public access block' $allPublicAccessBlocked 'all four controls enabled'

$endpoint = Invoke-AwsJson -Arguments @(
    'ec2', 'describe-vpc-endpoints', '--vpc-endpoint-ids', $outputs.S3GatewayEndpointId,
    '--region', $Region, '--output', 'json'
)
Add-Check 'S3 gateway endpoint' ($endpoint.VpcEndpoints[0].State -eq 'available') "State=$($endpoint.VpcEndpoints[0].State)"

$role = Invoke-AwsJson -Arguments @('iam', 'get-role', '--role-name', $outputs.LabRoleName, '--output', 'json')
$profile = Invoke-AwsJson -Arguments @('iam', 'get-instance-profile', '--instance-profile-name', $outputs.LabInstanceProfileName, '--output', 'json')
$profileRoleNames = @($profile.InstanceProfile.Roles | Select-Object -ExpandProperty RoleName)
Add-Check 'LabRole exists' ($role.Role.RoleName -eq $outputs.LabRoleName) $role.Role.Arn
Add-Check 'LabInstanceProfile contains LabRole' ($profileRoleNames -contains $outputs.LabRoleName) ($profileRoleNames -join ', ')

$failedChecks = @($checks | Where-Object { -not $_.passed })
$evidence = [ordered]@{
    schemaVersion = 1
    verifiedAtUtc = (Get-Date).ToUniversalTime().ToString('o')
    region = $Region
    account = $identity.Account
    principalArn = $identity.Arn
    stackName = $StackName
    stackId = $stack.StackId
    stackStatus = $stack.StackStatus
    outputs = $outputs
    checks = $checks
    resources = @($resourcesResponse.StackResourceSummaries | ForEach-Object {
        [ordered]@{
            logicalId = $_.LogicalResourceId
            type = $_.ResourceType
            status = $_.ResourceStatus
            physicalId = $_.PhysicalResourceId
        }
    })
    summary = [ordered]@{
        total = $checks.Count
        passed = $checks.Count - $failedChecks.Count
        failed = $failedChecks.Count
    }
}

$evidenceDirectory = Split-Path -Parent $EvidencePath
New-Item -ItemType Directory -Path $evidenceDirectory -Force | Out-Null
$evidence | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $EvidencePath -Encoding utf8
Write-Host "Evidence written to $EvidencePath"

if ($failedChecks.Count -gt 0) {
    exit 1
}
