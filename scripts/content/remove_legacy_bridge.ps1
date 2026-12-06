$ErrorActionPreference = 'Stop'

$targets = @(
  'src/content/chemistryMetadata.ts',
  'src/content/realCatalogue.ts',
  'src/content/realMenBundle.ts',
  'src/content/data/realPilot_c2aaed99.json',
  'src/ui/RealPlayerPilot.tsx',
  'src/ui/App.tsx.before-real-men-app-patch',
  'public/data/men'
)

foreach ($target in $targets) {
  if (Test-Path $target) {
    Remove-Item -Recurse -Force $target
    Write-Host "Removed $target"
  } else {
    Write-Host "Already absent: $target"
  }
}

if ((Test-Path 'src/content/data') -and -not (Get-ChildItem 'src/content/data' -Force | Select-Object -First 1)) {
  Remove-Item -Force 'src/content/data'
  Write-Host 'Removed empty src/content/data directory'
}

Write-Host 'Legacy real-men bridge cleanup: DONE'
