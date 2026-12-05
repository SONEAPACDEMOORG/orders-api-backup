# Run from inside the live repo folder, on the feature branch:
#   git checkout -b feature/order-search-export
#   ..\Session05-Demo-Kit\stage-pr-changes.ps1
# Copies the seeded feature code into the working tree as uncommitted changes.
$Kit = $PSScriptRoot
Copy-Item (Join-Path $Kit "pr-changes\*") (Get-Location) -Recurse -Force
git status --short
