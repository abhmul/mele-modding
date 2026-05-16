# Wiki Capture Scripts

Tools used to preserve the Legendary Explorer wiki locally for this investigation.

## `crawl-legendaryexplorer-wiki-html.ps1`

Crawls the `github-wiki-see.page` mirror index for the Legendary Explorer wiki and downloads every wiki page as HTML.

Default output:

```powershell
docs\legendaryexplorer-wiki-html
```

Run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\crawl-legendaryexplorer-wiki-html.ps1
```

Open `docs\legendaryexplorer-wiki-html\_index.html` or `Home.html` to browse the local snapshot. The script writes `_manifest.tsv` and rewrites internal wiki links to local HTML files.

## `export-legendaryexplorer-wiki.ps1`

Exports Markdown files from a local clone of the GitHub wiki Git repository. This avoids Windows checkout failures caused by wiki page titles that contain characters such as `:`.

Expected source by default:

```powershell
docs\LegendaryExplorer.wiki
```

Default output:

```powershell
docs\legendaryexplorer-wiki
```

Run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\export-legendaryexplorer-wiki.ps1
```

The script writes `_index.md` and `_manifest.tsv`, and rewrites internal GitHub wiki links to local Markdown files.
