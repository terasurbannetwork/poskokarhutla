# Ekspor tiap .xlsx di folder ke .pdf bernama sama (pengaturan cetak sudah ditulis pisah_peringkat.py).
param([string]$Dir)
$Dir = (Resolve-Path $Dir).Path
foreach ($f in Get-ChildItem $Dir -Filter *.xlsx | Where-Object { $_.Name -notlike '~$*' }) {
  $xl = New-Object -ComObject Excel.Application
  $xl.Visible = $false; $xl.DisplayAlerts = $false
  try {
    $t = Get-Date
    $wb = $xl.Workbooks.Open($f.FullName, 0, $true)
    $wb.ExportAsFixedFormat(0, ($f.FullName -replace '\.xlsx$', '.pdf'), 0, $true, $false)
    $wb.Close($false)
    "pdf $($f.BaseName) $([int]((Get-Date) - $t).TotalSeconds) dtk"
  } finally { $xl.Quit(); [System.Runtime.Interopservices.Marshal]::ReleaseComObject($xl) | Out-Null }
}
