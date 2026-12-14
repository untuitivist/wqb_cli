# Build a release candidate

Use a separate development environment with the `dev` dependencies installed. From the repository root, build the committed revision in a clean directory.

```powershell
python scripts/build_release.py --ref HEAD --outdir dist/candidate
```

Choose an empty output directory. The builder checks the wheel and source archive, then writes `BUILD_INFO.json` and `SHA256SUMS.txt` beside them.

Install the wheel into a fresh test environment and check the packaged entry points.

```powershell
$wheel = Get-Item dist/candidate/*.whl
python -m pip install $wheel.FullName
wqb --version
wqb sqlitesimu --help
wqb api stats
wqb docs show simulations/create/fixtures/regular_fastexpr_single.json
```
