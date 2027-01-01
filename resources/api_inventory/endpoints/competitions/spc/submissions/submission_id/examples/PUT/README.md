# Replace an SPC Prompt Submission

```text
wqb competition spc update-submission SUBMISSION_ID --method PUT --input spc-submission.json --dry-run
```

`PUT` expects the full submission object described by `/competitions/spc/submissions` and replaces remote state. Use `wqb competition spc submission-options` to choose a current modelFamily.
