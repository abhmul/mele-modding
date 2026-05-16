param(
    [string]$SourceRepo = (Join-Path $PSScriptRoot '..\docs\LegendaryExplorer.wiki'),
    [string]$OutputDir = (Join-Path $PSScriptRoot '..\docs\legendaryexplorer-wiki')
)

$ErrorActionPreference = 'Stop'

function ConvertTo-SafeFileName {
    param([Parameter(Mandatory = $true)][string]$Name)

    $safe = $Name
    foreach ($char in [System.IO.Path]::GetInvalidFileNameChars()) {
        $safe = $safe.Replace($char, '-')
    }

    # Keep names readable while avoiding Windows-unfriendly punctuation.
    $safe = $safe -replace '[:*?"<>|]', '-'
    $safe = $safe -replace '[^\u0020-\u007E]', '-'
    $safe = $safe -replace '\s+', '-'
    $safe = $safe -replace '-+', '-'
    $safe = $safe.Trim('-')
    return $safe
}

function ConvertTo-Slug {
    param([Parameter(Mandatory = $true)][string]$Path)

    $name = ($Path -replace '^.*[\\/]', '') -replace '\.[^.]+$', ''
    return [System.Uri]::UnescapeDataString($name)
}

function ConvertTo-GitHubWikiEncodedSlug {
    param([Parameter(Mandatory = $true)][string]$Slug)

    return ([System.Uri]::EscapeDataString($Slug)).
        Replace('(', '%28').
        Replace(')', '%29')
}

if (-not (Test-Path -LiteralPath (Join-Path $SourceRepo '.git'))) {
    throw "Source repo not found: $SourceRepo"
}

if (-not (Test-Path -LiteralPath $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir | Out-Null
}

$entries = & git -c core.quotePath=false -C $SourceRepo ls-tree -r --format='%(objectname)%x09%(path)' HEAD
if ($LASTEXITCODE -ne 0) {
    throw 'Failed to list wiki files from git.'
}

$pages = @()
$slugsToSafeNames = @{}

function Add-SlugAlias {
    param(
        [Parameter(Mandatory = $true)][hashtable]$Map,
        [Parameter(Mandatory = $true)][string]$Slug,
        [Parameter(Mandatory = $true)][string]$SafeName
    )

    if (-not [string]::IsNullOrWhiteSpace($Slug) -and -not $Map.ContainsKey($Slug)) {
        $Map[$Slug] = $SafeName
    }
}

foreach ($entry in $entries) {
    $parts = $entry -split "`t", 2
    if ($parts.Count -ne 2) {
        continue
    }

    $objectId = $parts[0]
    $originalPath = $parts[1]
    $safeName = ConvertTo-SafeFileName $originalPath
    $slug = ConvertTo-Slug $originalPath

    $pages += [pscustomobject]@{
        ObjectId = $objectId
        OriginalPath = $originalPath
        SafeName = $safeName
        Slug = $slug
    }

    Add-SlugAlias $slugsToSafeNames $slug $safeName
    Add-SlugAlias $slugsToSafeNames ([System.Uri]::EscapeDataString($slug)) $safeName
    Add-SlugAlias $slugsToSafeNames (ConvertTo-GitHubWikiEncodedSlug $slug) $safeName

    if ($slug -match '^(.*)-\([^)]*\)$') {
        Add-SlugAlias $slugsToSafeNames $Matches[1] $safeName
        Add-SlugAlias $slugsToSafeNames ([System.Uri]::EscapeDataString($Matches[1])) $safeName
        Add-SlugAlias $slugsToSafeNames (ConvertTo-GitHubWikiEncodedSlug $Matches[1]) $safeName
    }
}

if ($slugsToSafeNames.ContainsKey('Mass-Effect-2-&-3:-Redirecting,-Replacing-and-Adding-Audio-to-Conversations')) {
    $audioPage = $slugsToSafeNames['Mass-Effect-2-&-3:-Redirecting,-Replacing-and-Adding-Audio-to-Conversations']
    Add-SlugAlias $slugsToSafeNames 'Mass-Effect-3:-Redirecting,-Replacing-and-Adding-Audio-to-Conversations' $audioPage
    Add-SlugAlias $slugsToSafeNames ([System.Uri]::EscapeDataString('Mass-Effect-3:-Redirecting,-Replacing-and-Adding-Audio-to-Conversations')) $audioPage
}

foreach ($page in $pages) {
    $content = (& git -C $SourceRepo show $page.ObjectId) -join "`n"
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to read wiki file $($page.OriginalPath)"
    }

    foreach ($slug in ($slugsToSafeNames.Keys | Sort-Object Length -Descending)) {
        $escapedSlug = [regex]::Escape($slug)
        $safeName = $slugsToSafeNames[$slug]
        $content = $content -replace "https://github\.com/ME3Tweaks/(LegendaryExplorer|ME3Explorer)/wiki/$escapedSlug(?=[\)#\s])", $safeName
        $content = $content -replace "https://github\.com/ME3Tweaks/(LegendaryExplorer|ME3Explorer)/wiki/$escapedSlug$", $safeName
    }

    Set-Content -LiteralPath (Join-Path $OutputDir $page.SafeName) -Value $content -Encoding UTF8
}

$indexLines = @(
    '# Legendary Explorer Wiki',
    '',
    "Exported from https://github.com/ME3Tweaks/LegendaryExplorer.wiki.git on $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz').",
    '',
    '## Pages',
    ''
)

foreach ($page in ($pages | Sort-Object Slug)) {
    $title = $page.Slug -replace '-', ' '
    $indexLines += "- [$title]($($page.SafeName))"
}

Set-Content -LiteralPath (Join-Path $OutputDir '_index.md') -Value $indexLines -Encoding UTF8

$manifestLines = @('original_path	safe_name	object_id')
foreach ($page in ($pages | Sort-Object OriginalPath)) {
    $manifestLines += "$($page.OriginalPath)`t$($page.SafeName)`t$($page.ObjectId)"
}

Set-Content -LiteralPath (Join-Path $OutputDir '_manifest.tsv') -Value $manifestLines -Encoding UTF8

Write-Host "Exported $($pages.Count) wiki files to $OutputDir"
