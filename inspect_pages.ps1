$word = New-Object -ComObject Word.Application
$word.Visible = $false
$docPath = "C:\Users\AS1707\Desktop\AR-VR project\BTech_Project_Report_AR_Interior.docx"
$doc = $word.Documents.Open($docPath)

Write-Output "Total Pages: $($doc.ComputeStatistics(2))"
Write-Output "Sections: $($doc.Sections.Count)"
Write-Output "Paragraphs: $($doc.Paragraphs.Count)"
Write-Output "Tables: $($doc.Tables.Count)"

$doc.Close($false)
$word.Quit()
