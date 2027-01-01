# Portfolio impact

Choose an **unsubmitted** Alpha. The personal comparison endpoint can return HTTP 400 for an already submitted Alpha. The list and comparison commands preserve the HTTP status in `response.status_code`.

```text
wqb alpha list --status UNSUBMITTED --no-hidden --order=-dateCreated --limit 5
wqb alpha compare ALPHA_ID --max-wait-seconds 60
wqb alpha team-compare TEAM_ID ALPHA_ID
wqb alpha competition-compare COMPETITION_ID ALPHA_ID
wqb alpha turnover ALPHA_ID
```

The first comparison reads portfolio performance before and after adding the Alpha. The team and competition variants require access to the selected portfolio. Use `wqb alpha submit-status ALPHA_ID` for a single status read on an existing submission.
