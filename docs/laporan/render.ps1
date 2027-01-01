# Memperbarui daftar isi/gambar/tabel lewat Word (instance terpisah), menyimpan, lalu mengekspor PDF.
param([string]$Docx, [string]$Pdf)
$w = New-Object -ComObject Word.Application
try {
  if ($w.Documents.Count -ne 0) { throw 'instance Word ini sedang dipakai' }
  $w.Visible = $false; $w.DisplayAlerts = 0
  $doc = $w.Documents.Open($Docx, $false, $false, $false)
  $doc.Fields.Update() | Out-Null
  foreach ($t in $doc.TablesOfContents) { $t.Update() }
  foreach ($t in $doc.TablesOfFigures) { $t.Update() }
  $doc.Save()
  $doc.ExportAsFixedFormat($Pdf, 17)
  "halaman total: $($doc.ComputeStatistics(2))"
  $doc.Close($false)
} finally { if ($w.Documents.Count -eq 0) { $w.Quit() } }
