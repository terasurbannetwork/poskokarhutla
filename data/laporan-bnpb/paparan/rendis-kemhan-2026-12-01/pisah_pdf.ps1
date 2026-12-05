# Revisi 8 (Bang Ghozi, 1 Des 2026): sheet Peringkat Bencana jadi berkas sendiri; tiap Excel juga diekspor PDF.
# Pakai: powershell -ExecutionPolicy Bypass -File pisah_pdf.ps1 "<folder Revisi>"
param([string]$Dir)
$Dir = (Resolve-Path $Dir).Path
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false
function Atur-Cetak($ws) {
  $ws.Application.PrintCommunication = $false   # tanpa ini tiap properti PageSetup menunggu driver printer
  $ps = $ws.PageSetup
  if ($ws.Name -eq 'Peringkat Bencana') { $ps.PaperSize = 8 }   # A3: 33 kolom, supaya huruf tetap terbaca
  $ps.Zoom = $false; $ps.FitToPagesWide = 1; $ps.FitToPagesTall = $false
  $ps.CenterHorizontally = $true
  $ws.Application.PrintCommunication = $true
  "  $($ws.Name): area='$($ps.PrintArea)' judul='$($ps.PrintTitleRows)' orient=$($ps.Orientation) used=$($ws.UsedRange.Address())"
}
try {
  $pr = Join-Path $Dir "Peringkat Bencana per Provinsi.xlsx"
  $dibuat = $false
  foreach ($nama in "Lampiran Rendis Kemhan (Colored)", "Lampiran Rendis Kemhan (Uncolored)") {
    $p = Join-Path $Dir "$nama.xlsx"
    $wb = $xl.Workbooks.Open($p)
    $ada = $false; foreach ($s in $wb.Worksheets) { if ($s.Name -eq 'Peringkat Bencana') { $ada = $true } }
    if ($ada) {
      $wp = $wb.Worksheets.Item("Peringkat Bencana")
      if (-not $dibuat) {
        $wp.Copy()   # buku baru berisi sheet ini saja
        $nb = $xl.ActiveWorkbook
        Atur-Cetak $nb.Worksheets.Item(1)
        if (Test-Path $pr) { Remove-Item $pr }
        $nb.SaveAs($pr, 51)
        $nb.ExportAsFixedFormat(0, ($pr -replace '\.xlsx$', '.pdf'))
        $nb.Close($false); $dibuat = $true
      }
      $wp.Delete()
    }
    Atur-Cetak $wb.Worksheets.Item("Kebutuhan Peralatan")
    $wb.Worksheets.Item(1).Activate()
    $wb.Save()
    $wb.ExportAsFixedFormat(0, (Join-Path $Dir "$nama.pdf"))
    $wb.Close($false)
    "ok $nama"
  }
} finally { $xl.Quit(); [System.Runtime.Interopservices.Marshal]::ReleaseComObject($xl) | Out-Null }
