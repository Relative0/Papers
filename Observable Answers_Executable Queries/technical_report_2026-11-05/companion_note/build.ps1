param([string]$PdfLaTeX = "$env:LOCALAPPDATA\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe")
$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot 'source')
try {
    foreach ($pass in 1..2) {
        & $PdfLaTeX --disable-installer -interaction=nonstopmode -halt-on-error main.tex
        if ($LASTEXITCODE -ne 0) { throw "pdflatex pass $pass failed: $LASTEXITCODE" }
    }
} finally { Pop-Location }
