# Revisi 8 (Bang Ghozi, 1 Des 2026): kolom Keterangan dibuang di Excel dan PDF; kedua versi diekspor PDF.
# Pakai: powershell -ExecutionPolicy Bypass -File tanpa_keterangan.ps1 "<berkas.xlsx>" ...
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Berkas)
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false
try {
  foreach ($f in $Berkas) {
    $p = (Resolve-Path $f).Path
    $wb = $xl.Workbooks.Open($p)
    $ws = $wb.Worksheets.Item("Kebutuhan Peralatan")
    $kol = 0
    for ($k = 1; $k -le 20; $k++) { for ($r = 1; $r -le 16; $r++) { if ($ws.Cells.Item($r, $k).Text -eq 'Keterangan') { $kol = $k } } }
    if ($kol -gt 0) { [void]$ws.Columns.Item($kol).Delete() }
    $akhir = $ws.UsedRange.Row + $ws.UsedRange.Rows.Count - 1
    for ($r = 15; $r -le $akhir; $r++) {
      if ($ws.Cells.Item($r, 3).Text -eq '' -and $ws.Cells.Item($r, 2).Text -ne 'BNPB') { continue }
      [void]$ws.Rows.Item($r).AutoFit(); $ws.Rows.Item($r).RowHeight = $ws.Rows.Item($r).RowHeight + 6
    }
    if ($ws.Cells.Item(16, 2).Text -eq 'BNPB') { $ws.Rows.Item(16).RowHeight = [double]$ws.Rows.Item(17).RowHeight }
    "$p kolom=$kol printarea=$($ws.PageSetup.PrintArea) orient=$($ws.PageSetup.Orientation) used=$($ws.UsedRange.Address())"
    $wb.Save()
    $wb.Close($false)
  }
} finally { $xl.Quit(); [System.Runtime.Interopservices.Marshal]::ReleaseComObject($xl) | Out-Null }
