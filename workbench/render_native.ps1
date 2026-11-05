param([Parameter(Mandatory=$true)][string]$Jobs,
      [Parameter(Mandatory=$true)][string]$Source,
      [Parameter(Mandatory=$true)][string]$Output)
$ErrorActionPreference = 'Stop'
$jobsData = Get-Content -LiteralPath $Jobs -Raw -Encoding UTF8 | ConvertFrom-Json
New-Item -ItemType Directory -Path $Output -Force | Out-Null
$app = New-Object -ComObject PowerPoint.Application
foreach ($job in $jobsData) {
    $deck = $app.Presentations.Open((Join-Path $Source $job.filename), -1, 0, 0)
    try {
        if ($deck.Slides.Count -ne $job.pages) { throw "Slide count changed for $($job.id)" }
        $ratio = $deck.PageSetup.SlideWidth / $deck.PageSetup.SlideHeight
        $width = [int][Math]::Round([Math]::Min(1200,1000*$ratio))
        $height = [int][Math]::Round($width/$ratio)
        for($i=1;$i -le $deck.Slides.Count;$i++){
            $file = Join-Path $Output ("{0}-{1:D3}.png" -f $job.id,$i)
            $deck.Slides.Item($i).Export($file,'PNG',$width,$height)
        }
        Write-Output ("Rendered {0}: {1} pages" -f $job.id,$deck.Slides.Count)
    } finally { $deck.Close() }
}
