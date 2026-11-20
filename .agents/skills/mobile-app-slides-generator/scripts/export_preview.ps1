param (
    [Parameter(Mandatory=$true)]
    [string]$PptxPath,
    [string]$OutputDir = "preview_slides",
    [int]$SlideIndex = 0
)

if (-not (Test-Path $PptxPath)) {
    Write-Error "Không tìm thấy file PPTX: $PptxPath"
    exit 1
}

$FullPptxPath = (Resolve-Path $PptxPath).Path

if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
}
$FullOutputDir = (Resolve-Path $OutputDir).Path

$ppt = New-Object -ComObject PowerPoint.Application
$pres = $null
try {
    # Open(FileName, ReadOnly, Untitled, WithWindow)
    $pres = $ppt.Presentations.Open($FullPptxPath, -1, 0, 0)
    $total = $pres.Slides.Count
    
    if ($SlideIndex -gt 0 -and $SlideIndex -le $total) {
        $outFile = Join-Path $FullOutputDir ("slide_{0:D2}.png" -f $SlideIndex)
        $pres.Slides.Item($SlideIndex).Export($outFile, "PNG", 1920, 1080)
        Write-Host "-> Đã xuất Slide $SlideIndex/$total ra ảnh Full HD: $outFile"
    } else {
        for ($i = 1; $i -le $total; $i++) {
            $outFile = Join-Path $FullOutputDir ("slide_{0:D2}.png" -f $i)
            $pres.Slides.Item($i).Export($outFile, "PNG", 1920, 1080)
        }
        Write-Host "-> Đã xuất toàn bộ $total slides ra thư mục: $FullOutputDir"
    }
} finally {
    if ($pres) {
        $pres.Close()
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pres) | Out-Null
    }
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
}
