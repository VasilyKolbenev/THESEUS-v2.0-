# Optional cache preparation, run from ProjectNous. Does not overwrite downloaded tiles.
$ErrorActionPreference='Stop'
$base=Join-Path (Get-Location) 'runtime/atlas-data'
[System.IO.Directory]::CreateDirectory($base)|Out-Null
function Get-AtlasDataset([string]$name, [string]$address) {
  $target=Join-Path $base $name
  if(-not (Test-Path -LiteralPath $target)){
    try {Invoke-WebRequest -UseBasicParsing -Uri $address -OutFile $target -TimeoutSec 30 -ErrorAction Stop}
    catch {Write-Output ("Failed $name "+$_.Exception.Message);return}
  }
  Write-Output ("{0} {1}" -f $name,(Get-Item -LiteralPath $target).Length)
}
Get-AtlasDataset 'towns.csv' 'https://raw.githubusercontent.com/epogrebnyak/ru-cities/main/assets/towns.csv'
Get-AtlasDataset 'countries.json' 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson'
Get-AtlasDataset 'rivers.json' 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_rivers_lake_centerlines.geojson'
Get-AtlasDataset 'lakes.json' 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_lakes.geojson'
Get-AtlasDataset 'regions.json' 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_1_states_provinces_lines.geojson'
Get-AtlasDataset 'land.json' 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson'
foreach($x in 0,4,5,6,7){ foreach($y in 0,1,2,3) {Get-AtlasDataset "h-$x-$y.png" "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/3/$x/$y.png"}}
