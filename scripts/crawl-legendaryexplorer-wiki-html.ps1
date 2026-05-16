param(
    [string]$BaseUrl = 'https://github-wiki-see.page/m/ME3Tweaks/LegendaryExplorer/wiki',
    [string]$IndexUrl = 'https://github-wiki-see.page/m/ME3Tweaks/LegendaryExplorer/wiki_index',
    [string]$OutputDir = (Join-Path $PSScriptRoot '..\docs\legendaryexplorer-wiki-html'),
    [int]$DelayMs = 300,
    [int]$MaxRetries = 3
)

$ErrorActionPreference = 'Stop'

function ConvertTo-SafeFileName {
    param([Parameter(Mandatory = $true)][string]$Name)

    $safe = $Name
    foreach ($char in [System.IO.Path]::GetInvalidFileNameChars()) {
        $safe = $safe.Replace($char, '-')
    }

    $safe = $safe -replace '[:*?"<>|]', '-'
    $safe = $safe -replace '[^\u0020-\u007E]', '-'
    $safe = $safe -replace '\s+', '-'
    $safe = $safe -replace '-+', '-'
    $safe = $safe.Trim('-')
    if ([string]::IsNullOrWhiteSpace($safe)) {
        return 'Home'
    }
    return $safe
}

function Get-DecodedText {
    param([Parameter(Mandatory = $true)][string]$Text)

    return [System.Net.WebUtility]::HtmlDecode([System.Uri]::UnescapeDataString($Text))
}

function ConvertTo-UrlSlug {
    param([Parameter(Mandatory = $true)][string]$Slug)

    return ([System.Uri]::EscapeDataString($Slug)).
        Replace('(', '%28').
        Replace(')', '%29')
}

function Get-SlugFromWikiUrl {
    param(
        [Parameter(Mandatory = $true)][string]$Href,
        [Parameter(Mandatory = $true)][string]$MirrorPath
    )

    $decodedHref = [System.Net.WebUtility]::HtmlDecode($Href)
    if ($decodedHref -match '^(?<url>[^#?]+)(?<frag>#[^?]*)?') {
        $decodedHref = $Matches.url
    }

    if ($decodedHref -eq $IndexUrl -or $decodedHref -eq '/m/ME3Tweaks/LegendaryExplorer/wiki_index') {
        return '_index'
    }

    if ($decodedHref -eq $BaseUrl -or $decodedHref -eq "$BaseUrl/" -or $decodedHref -eq $MirrorPath -or $decodedHref -eq "$MirrorPath/") {
        return 'Home'
    }

    $escapedMirrorPath = [regex]::Escape($MirrorPath)
    if ($decodedHref -match "^https://github-wiki-see\.page$escapedMirrorPath/(?<slug>[^#?]+)$") {
        return Get-DecodedText $Matches.slug
    }

    if ($decodedHref -match "^$escapedMirrorPath/(?<slug>[^#?]+)$") {
        return Get-DecodedText $Matches.slug
    }

    if ($decodedHref -match '^https://github\.com/ME3Tweaks/(LegendaryExplorer|ME3Explorer)/wiki/(?<slug>[^#?]+)$') {
        return Get-DecodedText $Matches.slug
    }

    return $null
}

function Invoke-CurlDownload {
    param(
        [Parameter(Mandatory = $true)][string]$Url,
        [Parameter(Mandatory = $true)][string]$OutFile
    )

    $attempt = 0
    while ($true) {
        $attempt++
        & curl.exe --ssl-no-revoke --globoff -L --fail --silent --show-error `
            --user-agent 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125 Safari/537.36' `
            -o $OutFile $Url

        if ($LASTEXITCODE -eq 0) {
            break
        }

        if ($attempt -ge $MaxRetries) {
            throw "curl failed with exit code $LASTEXITCODE for $Url"
        }

        Start-Sleep -Seconds $attempt
    }
    if (-not (Test-Path -LiteralPath $OutFile)) {
        throw "curl completed but did not create output file for $Url"
    }
}

function Add-SlugAlias {
    param(
        [Parameter(Mandatory = $true)][hashtable]$Aliases,
        [Parameter(Mandatory = $true)][string]$Slug,
        [Parameter(Mandatory = $true)][string]$FileName
    )

    if (-not [string]::IsNullOrWhiteSpace($Slug) -and -not $Aliases.ContainsKey($Slug)) {
        $Aliases[$Slug] = $FileName
    }
}

$outputRoot = Resolve-Path -LiteralPath (Split-Path -Parent $OutputDir) -ErrorAction SilentlyContinue
if (-not $outputRoot) {
    New-Item -ItemType Directory -Path (Split-Path -Parent $OutputDir) | Out-Null
}
if (-not (Test-Path -LiteralPath $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir | Out-Null
}

$baseUri = [Uri]$BaseUrl
$mirrorPath = $baseUri.AbsolutePath.TrimEnd('/')
$tempDir = Join-Path ([System.IO.Path]::GetTempPath()) ('lex-wiki-crawl-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tempDir | Out-Null

try {
    $indexRaw = Join-Path $tempDir 'wiki_index.html'
    Invoke-CurlDownload -Url $IndexUrl -OutFile $indexRaw
    $indexHtml = Get-Content -Raw -LiteralPath $indexRaw -Encoding UTF8

    $slugs = [ordered]@{}
    $slugs['Home'] = $BaseUrl
    $slugs['_index'] = $IndexUrl

    foreach ($match in [regex]::Matches($indexHtml, 'href\s*=\s*"(?<href>[^"]+)"', 'IgnoreCase')) {
        $href = $match.Groups['href'].Value
        $slug = Get-SlugFromWikiUrl -Href $href -MirrorPath $mirrorPath
        if ($slug -and $slug -ne '_index' -and $slug -ne 'Home') {
            $slugs[$slug] = "$BaseUrl/$(ConvertTo-UrlSlug $slug)"
        }
    }

    $pages = @()
    $aliases = @{}
    foreach ($slug in $slugs.Keys) {
        $fileName = if ($slug -eq '_index') { '_index.html' } else { "$(ConvertTo-SafeFileName $slug).html" }
        $pages += [pscustomobject]@{
            Slug = $slug
            Url = $slugs[$slug]
            FileName = $fileName
        }

        Add-SlugAlias $aliases $slug $fileName
        Add-SlugAlias $aliases ([System.Uri]::EscapeDataString($slug)) $fileName
        Add-SlugAlias $aliases (([System.Uri]::EscapeDataString($slug)).Replace('(', '%28').Replace(')', '%29')) $fileName
        if ($slug -match '^(.*)-\([^)]*\)$') {
            Add-SlugAlias $aliases $Matches[1] $fileName
            Add-SlugAlias $aliases ([System.Uri]::EscapeDataString($Matches[1])) $fileName
            Add-SlugAlias $aliases (([System.Uri]::EscapeDataString($Matches[1])).Replace('(', '%28').Replace(')', '%29')) $fileName
        }
    }

    if ($aliases.ContainsKey('Mass-Effect-2-&-3:-Redirecting,-Replacing-and-Adding-Audio-to-Conversations')) {
        $audioFile = $aliases['Mass-Effect-2-&-3:-Redirecting,-Replacing-and-Adding-Audio-to-Conversations']
        Add-SlugAlias $aliases 'Mass-Effect-3:-Redirecting,-Replacing-and-Adding-Audio-to-Conversations' $audioFile
        Add-SlugAlias $aliases ([System.Uri]::EscapeDataString('Mass-Effect-3:-Redirecting,-Replacing-and-Adding-Audio-to-Conversations')) $audioFile
    }

    foreach ($page in $pages) {
        $rawPath = Join-Path $tempDir $page.FileName
        Invoke-CurlDownload -Url $page.Url -OutFile $rawPath
        $html = Get-Content -Raw -LiteralPath $rawPath -Encoding UTF8

        $html = [regex]::Replace($html, 'href\s*=\s*"(?<href>[^"]+)"', {
            param($match)

            $href = $match.Groups['href'].Value
            $fragment = ''
            if ($href -match '(?<base>[^#]*)(?<fragment>#.*)$') {
                $hrefBase = $Matches.base
                $fragment = $Matches.fragment
            } else {
                $hrefBase = $href
            }

            if ([string]::IsNullOrWhiteSpace($hrefBase)) {
                return $match.Value
            }

            $slug = Get-SlugFromWikiUrl -Href $hrefBase -MirrorPath $mirrorPath
            if ($slug -and $aliases.ContainsKey($slug)) {
                return "href=""$($aliases[$slug])$fragment"""
            }

            return $match.Value
        }, 'IgnoreCase')

        Set-Content -LiteralPath (Join-Path $OutputDir $page.FileName) -Value $html -Encoding UTF8
        if ($DelayMs -gt 0) {
            Start-Sleep -Milliseconds $DelayMs
        }
    }

    $manifestLines = @('slug	url	file_name')
    foreach ($page in ($pages | Sort-Object Slug)) {
        $manifestLines += "$($page.Slug)`t$($page.Url)`t$($page.FileName)"
    }
    Set-Content -LiteralPath (Join-Path $OutputDir '_manifest.tsv') -Value $manifestLines -Encoding UTF8

    $summary = @(
        '# Legendary Explorer Wiki HTML Crawl',
        '',
        "Source index: $IndexUrl",
        "Crawled at: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz')",
        "Pages: $($pages.Count)",
        '',
        'Open `_index.html` or `Home.html` to browse the local snapshot.'
    )
    Set-Content -LiteralPath (Join-Path $OutputDir '_crawl-summary.md') -Value $summary -Encoding UTF8

    Write-Host "Crawled $($pages.Count) wiki pages to $OutputDir"
}
finally {
    if (Test-Path -LiteralPath $tempDir) {
        Remove-Item -LiteralPath $tempDir -Recurse -Force
    }
}
