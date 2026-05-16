$ErrorActionPreference = 'Stop'
$docPath = Join-Path (Get-Location) 'SCRIA_Final_Report_Condensed.docx'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($docPath)
    $pages = $doc.ComputeStatistics(2)
    Write-Output "PAGES=$pages"
    $doc.Close()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($doc) | Out-Null
}
finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
