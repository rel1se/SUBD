$ErrorActionPreference = 'Stop'
$reportRoot = Join-Path (Split-Path $PSScriptRoot -Parent) 'report'
$reportPath = (Get-ChildItem -LiteralPath $reportRoot -Filter '*.docx' | Select-Object -First 1).FullName
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $document = $word.Documents.Open($reportPath)
    $document.Fields.Update() | Out-Null
    $document.Repaginate()
    foreach ($contents in $document.TablesOfContents) { $contents.Update() }
    $document.Save()
    $document.Close(0)
} finally {
    $word.Quit()
}
