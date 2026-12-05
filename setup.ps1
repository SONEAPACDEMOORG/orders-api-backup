# Usage: .\setup.ps1 https://github.com/<owner>/<new-empty-repo>.git
# Live repo -> answer n at the prompt. Backup repo -> answer y.
param([Parameter(Mandatory=$true)][string]$Remote)
$ErrorActionPreference = "Stop"
$Kit = $PSScriptRoot
$Name = [System.IO.Path]::GetFileNameWithoutExtension(($Remote.TrimEnd('/') -split '/')[-1])
$Work = Join-Path (Split-Path $Kit -Parent) $Name
if (Test-Path $Work) { Remove-Item $Work -Recurse -Force }
New-Item -ItemType Directory $Work | Out-Null
Copy-Item (Join-Path $Kit "baseline\*") $Work -Recurse -Force
Copy-Item (Join-Path $Kit "baseline\.github") $Work -Recurse -Force
Copy-Item (Join-Path $Kit "baseline\.gitignore") $Work -Force
Set-Location $Work
git init -b main
git add .; git commit -m "Orders API baseline"
git remote add origin $Remote
git push -u origin main
Write-Host ""
Write-Host "main is pushed to $Remote"
Write-Host "Now, in the repo Settings: Advanced Security (Dependency graph, Dependabot alerts,"
Write-Host "Dependabot security updates, Secret Protection, Push protection, CodeQL default setup)"
Write-Host "and Rules > Rulesets (require a pull request with 1 approval on main)."
$Answer = Read-Host "Push the seeded PR branch too? (y = backup repo, n = live repo) [n]"
if ($Answer -eq "y") {
  git checkout -b feature/order-search-export
  Copy-Item (Join-Path $Kit "pr-changes\*") $Work -Recurse -Force
  git add .; git commit -m "Add order search, invoice, export and bulk import"
  git push -u origin feature/order-search-export
  Write-Host "Done. Open a pull request from feature/order-search-export into main."
} else {
  Write-Host "Done. Local folder for the live demo: $Work"
}
