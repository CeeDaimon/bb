param(
    [Parameter(Mandatory=$true)]
    [string]$Version
)

$ErrorActionPreference = "Stop"

# Verify build & twine are installed
foreach ($mod in @("build", "twine")) {
    $ok = python -c "import importlib.util; print(1 if importlib.util.find_spec('$mod') else 0)"
    if ($ok.Trim() -ne "1") {
        throw "Missing '$mod'. Install with: python -m pip install build twine"
    }
}

# Update version in pyproject.toml, __init__.py, main.py, and test_bb.py
@"
import re
from pathlib import Path

v = "$Version"

p = Path("pyproject.toml")
t = p.read_text(encoding="utf-8")
t, n = re.subn(r'(?m)^version\s*=\s*"[^"]+"', f'version = "{v}"', t, count=1)
assert n == 1, "pyproject.toml version not updated"
p.write_text(t, encoding="utf-8")

p = Path("src/bb/__init__.py")
p.write_text(f'__version__ = "{v}"\n', encoding="utf-8")

p = Path("src/bb/main.py")
t = p.read_text(encoding="utf-8")
t, n = re.subn(r'print\("bb [^"]+"\)', f'print("bb {v}")', t, count=1)
assert n == 1, "main.py --version string not updated"
p.write_text(t, encoding="utf-8")

p = Path("tests/test_bb.py")
t = p.read_text(encoding="utf-8")
t, n = re.subn(r'"bb [^"]+" in p\.stdout', f'"bb {v}" in p.stdout', t, count=1)
assert n == 1, "tests/test_bb.py version check not updated"
p.write_text(t, encoding="utf-8")
print(f"Updated version to {v}")
"@ | python -
if ($LASTEXITCODE -ne 0) { throw "Version bump failed" }

# Run full verification (including clean wheel test)
& "$PSScriptRoot\verify.ps1"
if ($LASTEXITCODE -ne 0) { throw "Verification failed" }

# Commit, tag, push, and upload to PyPI
git add pyproject.toml src/bb/__init__.py src/bb/main.py tests/test_bb.py
git commit -m "release: v$Version"
git tag "v$Version"
git push
git push origin "v$Version"

python -m twine upload dist\*
if ($LASTEXITCODE -ne 0) { throw "Twine upload failed" }

Write-Host "`nReleased bb-agent v$Version to GitHub + PyPI!" -ForegroundColor Green
