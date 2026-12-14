# Argument Examples

Authentication status:

```powershell
wqb shortcut whoami
```

Create and wait for a simulation:

```powershell
wqb shortcut simulate --input resources/docs/commands/simulations/create/fixtures/regular_fastexpr_single.json --output simulate_output.json
```

Alpha report:

```powershell
wqb shortcut alpha-report rKbwexz3 --output alpha_report_output.json
```

Data fields:

```powershell
wqb quick data-fields --region USA --delay 1 --universe TOP3000 --search volume --limit 5
```
