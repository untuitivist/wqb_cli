# Competitions and leaderboards

Use the first day of the relevant quarter for dated Genius rankings. Replace the example date and IDs with the ones you need.

```text
wqb consultant boards genius --date 2026-10-01 --aggregate user --limit 10
wqb competition leaderboard COMPETITION_ID --limit 10
wqb competition submissions COMPETITION_ID --limit 10
wqb user teams
wqb team get TEAM_ID
```

Access depends on the competition. A 403 from the submissions list means the account could not read that list. Use `--save-as` with `competition icon` and `competition banner` to download to a new file.

## SPC prompts

Inspect the current model choices with `submission-options`. A new prompt requires `name`, `prompt`, `sampleOutput` (a JSON string up to 100,000 characters), `modelFamily`, `weight` and `updateFrequency`. Use a weight between 0 and 1 with up to two decimal places.

```text
wqb competition spc submission-options
wqb competition spc submissions --weight-min 0 --limit 10
wqb competition spc create-submission --input prompt.json --dry-run
wqb competition spc update-submission SUBMISSION_ID --method PATCH --input weight.json --dry-run
```

## File submissions

For competitions accepting a file and description, preview the multipart request with an existing local file. Removing `--dry-run` sends the submission.

```text
wqb competition upload COMPETITION_ID --file entry.csv --description Example --dry-run
```
