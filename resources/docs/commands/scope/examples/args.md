# Argument Examples

List files:

```powershell
wqb scope files
```

List scopes:

```powershell
wqb scope list
```

Show a scope:

```powershell
wqb scope show USA_1
```

Top datafields:

```powershell
wqb scope top USA_1 --group datafield --metric sharpe_ratio --min-count 5 --limit 10
```

Search datafields:

```powershell
wqb scope search USA_1 volume --group datafield --limit 10
```

Neutralization ranking:

```powershell
wqb scope neutralization USA_1 --group mean --metric sharpe_ratio
```

Full pickle table summary:

```powershell
wqb scope pickle-summary USA_1 --sample 1
```

Full pickle alpha detail rows filtered by datafield:

```powershell
wqb scope alpha-rows USA_1 --table base --datafield volume --limit 3 --columns id,datafield,dataset,category
```
