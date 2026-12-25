param(
    [switch]$Live,
    [switch]$SkipWheelTest
)

$ErrorActionPreference = "Stop"

function Run-Step($label, $block) {
    Write-Host "`n==> $label" -ForegroundColor Cyan
    & $block
    if ($LASTEXITCODE -ne 0) {
        throw "Failed at step: $label (exit $LASTEXITCODE)"
    }
}

Run-Step "Git status & recent commits" {
    git status -sb
    git log -n 2 --oneline
}

Run-Step "CLI entrypoint (bb --version)" {
    bb --version
    python -m bb --version
}

Run-Step "Test suite (tests/test_bb.py)" {
    if ($Live) {
        python tests\test_bb.py --live
    } else {
        python tests\test_bb.py
    }
}

if (-not $SkipWheelTest) {
    $hasBuild = python -c "import importlib.util; print(1 if importlib.util.find_spec('build') else 0)"
    if ($hasBuild.Trim() -ne "1") {
        Write-Host "`n==> Skipping wheel smoke test ('build' not installed; run: pip install build)" -ForegroundColor Yellow
    } else {
        $tmpVenv = Join-Path $env:TEMP ("bb-wheel-test-" + [guid]::NewGuid().ToString("N").Substring(0, 8))
        try {
            Run-Step "Build wheel & test clean-venv install" {
                Remove-Item -Recurse -Force dist -ErrorAction SilentlyContinue
                python -m build
                $whl = Get-ChildItem dist\*.whl | Select-Object -First 1 -ExpandProperty FullName
                python -m venv $tmpVenv
                & "$tmpVenv\Scripts\pip.exe" install --quiet $whl
                & "$tmpVenv\Scripts\bb.exe" --version
                & "$tmpVenv\Scripts\python.exe" -m bb --version
            }
        } finally {
            Remove-Item -Recurse -Force $tmpVenv -ErrorAction SilentlyContinue
        }
    }
}

Write-Host "`nALL CHECKS PASSED!" -ForegroundColor Green
