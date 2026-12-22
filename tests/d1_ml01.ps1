# Invoke with PowerShell 7 from the project root. Only redirect old tests' output and tmp paths.
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath (Split-Path $PSScriptRoot)
$nodeBase = ((Get-Content -LiteralPath "dashboard/verify.cmd" | Select-String 'set "RUNTIME=').Line -split '"')[1].Substring(8)
$env:NODE_PATH = "$nodeBase\node_modules"
$env:TEMP = "$PWD\tmp"
$env:TMP = $env:TEMP
$py = "$PWD\runtime\venv\Scripts\python.exe"
$node = "$nodeBase\bin\node.exe"
$run = 'reports/ML02/check-' + [guid]::NewGuid().ToString('N')
New-Item -ItemType Directory -Path $run | Out-Null
Write-Output $run
foreach ($file in @("startup.py","protocol.py","ui.cjs")) {
    $src = Get-Content -Raw -Encoding utf8 -LiteralPath "tests/$file"
    $dst = "tmp/" + [guid]::NewGuid().ToString('N') + "-" + $file
    $copy = $src.Replace("reports/ML01",$run)
    if ($file -eq "startup.py") {
        # Even the launcher's directory ACL calls stay in the scratch installation.
        $copy = $copy.Replace("    original = target.start", "    app.restrict = lambda p: restrict(base / 'scratch' / p.name)`n    original = target.start")
    }
    if ($file -eq "protocol.py") {
        $copy = $copy.Replace("from instance import", "sys.path.insert(0,str(Path(__file__).absolute().parents[1] / 'tests'))`nfrom instance import")
    }
    Set-Content -LiteralPath $dst -Value $copy -Encoding utf8
    if ($file.EndsWith(".py")) { & $py -I -B $dst } else { & $node $dst --full }
    if ($LASTEXITCODE) { throw "$file failed" }
}
& $node tests/events.mjs
if ($LASTEXITCODE) { throw "events failed" }
