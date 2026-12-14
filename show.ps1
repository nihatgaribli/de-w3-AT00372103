# Prints whoami, date and the student ID, then the output of one step,
# so that every screenshot shows all three as the assignment requires.
# Usage: ./show.ps1 <ID> <step>
#   step: load | queries | injection | all
param(
    [Parameter(Mandatory = $true)][int]$Id,
    [Parameter(Mandatory = $true)][ValidateSet("load", "queries", "injection", "all")][string]$Step
)
$env:PYTHONIOENCODING = "utf-8"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
function Show-Header {
    Write-Host ("-" * 60)
    Write-Host "whoami : $(whoami)"
    Write-Host "date   : $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
    Write-Host "Ad     : Nihat Garibli (M656a4)"
    Write-Host "ID     : AT00372103 (generator: $Id)"
    Write-Host ("-" * 60)
}
Show-Header
switch ($Step) {
    "load"      { python src/load.py $Id }
    "queries"   { python src/queries.py $Id }
    "injection" { python src/injection.py $Id }
    "all"       { python run_all.py $Id }
}
# Repeat the header so it is visible even when the output scrolls.
Show-Header
