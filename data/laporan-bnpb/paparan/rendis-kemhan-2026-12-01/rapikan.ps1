# Rapikan tinggi baris dan lebar kolom pakai ukuran Excel sendiri, supaya tidak ada teks terpotong atau mepet.
# Pakai: powershell -ExecutionPolicy Bypass -File rapikan.ps1 "<berkas.xlsx>" ["<berkas2.xlsx>" ...]
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Berkas)

$JARAK_TEKS = 12   # tambahan tinggi (pt) untuk baris berisi Keterangan: 6 pt atas, 6 pt bawah
$JARAK_BIASA = 6   # tambahan tinggi (pt) untuk baris lain

function Rapikan-Kolom($ws, $kolom) {
    $c = $ws.Columns.Item($kolom)
    $lama = $c.ColumnWidth
    [void]$c.AutoFit()
    $perlu = $c.ColumnWidth + 2
    $c.ColumnWidth = [Math]::Max($lama, $perlu)
}

function Rapikan-Baris($ws, $r, $tambah) {
    $row = $ws.Rows.Item($r)
    [void]$row.AutoFit()
    $row.RowHeight = [Math]::Min(409, $row.RowHeight + $tambah)
}

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.ScreenUpdating = $false
try {
    foreach ($f in $Berkas) {
        $p = (Resolve-Path $f).Path
        $wb = $xl.Workbooks.Open($p)
        # Sheet utama
        $ws = $wb.Worksheets.Item("Kebutuhan Peralatan")
        # Baris BNPB nomor 1 sebelum Aceh (Bang Ghozi, 1 Des 2026); disisipkan lewat Excel supaya rumus, sel gabungan, area cetak ikut geser
        if ($ws.Cells.Item(16, 2).Text -ne 'BNPB') {
            [void]$ws.Rows.Item(16).Insert(-4121, 1)   # geser ke bawah, format dari baris di bawahnya
            $ws.Cells.Item(16, 1).Value2 = 1
            $ws.Cells.Item(16, 2).Value2 = 'BNPB'
            [void]$ws.Range("B16:C16").Merge()
            $ws.Range("B16").HorizontalAlignment = -4108
            $ws.Range("B16").Font.Bold = $true
            foreach ($k in 4..8) { $ws.Cells.Item(16, $k).Value2 = '-'; $ws.Cells.Item(16, $k).HorizontalAlignment = -4108; $ws.Cells.Item(16, $k).Interior.Pattern = -4142 }
            $ws.Cells.Item(16, 9).Value2 = 8
            $ws.Cells.Item(16, 9).Interior.Pattern = -4142
            $ws.Cells.Item(16, 10).Value2 = ''
            $akhir = $ws.UsedRange.Row + $ws.UsedRange.Rows.Count - 1
            for ($r = 17; $r -le $akhir; $r++) {
                $v = $ws.Cells.Item($r, 1).Value2
                if ($v -is [double]) { $ws.Cells.Item($r, 1).Value2 = $v + 1 }
            }
            # HT BNPB ikut total nasional (baris Total terakhir)
            for ($r = $akhir; $r -ge 17; $r--) {
                $fm = $ws.Cells.Item($r, 9).Formula
                if ($ws.Cells.Item($r, 3).Text -eq 'Total' -and $fm -like '=I*+I*') { $ws.Cells.Item($r, 9).Formula = $fm + '+I16'; break }
            }
        }
        foreach ($k in 2, 3) { Rapikan-Kolom $ws $k }
        $akhir = $ws.UsedRange.Row + $ws.UsedRange.Rows.Count - 1
        Rapikan-Baris $ws 15 $JARAK_BIASA
        for ($r = 16; $r -le $akhir; $r++) {
            if ($ws.Cells.Item($r, 3).Text -eq '') { continue }
            if ($ws.Cells.Item($r, 10).Text -ne '') { Rapikan-Baris $ws $r $JARAK_TEKS } else { Rapikan-Baris $ws $r $JARAK_BIASA }
        }
        # baris BNPB (B:C digabung, AutoFit mengabaikannya) setinggi baris Provinsi di bawahnya
        if ($ws.Cells.Item(16, 2).Text -eq 'BNPB') { $ws.Rows.Item(16).RowHeight = [double]$ws.Rows.Item(17).RowHeight }
        # Sheet peringkat
        $wp = $wb.Worksheets.Item("Peringkat Bencana")
        foreach ($k in 2, 3) { Rapikan-Kolom $wp $k }
        $akhir = $wp.UsedRange.Row + $wp.UsedRange.Rows.Count - 1
        # baris 4 berisi sel gabungan (AutoFit Excel mengabaikannya), tingginya diatur skrip Python
        for ($r = 5; $r -le $akhir; $r++) {
            if ($wp.Cells.Item($r, 3).Text -eq '' -and $r -gt 5) { continue }
            Rapikan-Baris $wp $r $JARAK_BIASA
        }
        $wb.Worksheets.Item(1).Activate()
        $wb.Save(); $wb.Close($false)
        "rapi: $p"
    }
} finally {
    $xl.Quit(); [System.Runtime.Interopservices.Marshal]::ReleaseComObject($xl) | Out-Null
}
