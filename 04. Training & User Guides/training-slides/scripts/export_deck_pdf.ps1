param (
    [Parameter(Mandatory=$true)]
    [string]$PptxPath,
    [string]$PdfPath = "",
    [string]$ExportPngDir = ""
)

if (-not (Test-Path $PptxPath)) {
    Write-Error "Không tìm thấy file PPTX: $PptxPath"
    exit 1
}

$FullPptxPath = (Resolve-Path $PptxPath).Path

if (-not $PdfPath) {
    $PdfPath = [System.IO.Path]::ChangeExtension($FullPptxPath, ".pdf")
} else {
    $PdfPath = [System.IO.Path]::GetFullPath($PdfPath)
}

$ppt = New-Object -ComObject PowerPoint.Application
$pres = $null
try {
    $pres = $ppt.Presentations.Open($FullPptxPath, -1, 0, 0)
    # Định dạng ppSaveAsPDF = 32
    $pres.SaveAs($PdfPath, 32)
    Write-Host "-> Đã xuất bài giảng sang file PDF thành công: $PdfPath"

    if ($ExportPngDir) {
        if (-not (Test-Path $ExportPngDir)) {
            New-Item -ItemType Directory -Force -Path $ExportPngDir | Out-Null
        }
        $FullPngDir = (Resolve-Path $ExportPngDir).Path
        $total = $pres.Slides.Count
        for ($i = 1; $i -le $total; $i++) {
            $outFile = Join-Path $FullPngDir ("slide_{0:D2}.png" -f $i)
            $pres.Slides.Item($i).Export($outFile, "PNG", 1920, 1080)
        }
        Write-Host "-> Đã xuất toàn bộ $total slides ra ảnh PNG Full HD tại: $FullPngDir"
    }
} finally {
    if ($pres) {
        $pres.Close()
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pres) | Out-Null
    }
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
}
