[CmdletBinding()]
param(
    [string] $RepoRoot
)

$ErrorActionPreference = 'Stop'
if (!$PSBoundParameters.ContainsKey('RepoRoot')) { $RepoRoot = Split-Path -Parent $PSScriptRoot }
$skillsRoot = Join-Path $RepoRoot 'skills'

if (!(Test-Path -LiteralPath $skillsRoot)) {
    throw "Skills root not found: $skillsRoot"
}

Get-ChildItem -Path $skillsRoot -Filter SKILL.md -Recurse -File |
    Where-Object { $_.FullName -notmatch "[\\/]node_modules[\\/]" -and $_.FullName -notmatch "[\\/](deprecated|vendor)[\\/]" } |
    ForEach-Object {
        $skillDir = $_.Directory.FullName
        $relative = $skillDir.Substring($RepoRoot.Length) -replace '^[\\/]+', ''
        $relative -replace '\\', '/'
    } |
    Sort-Object
