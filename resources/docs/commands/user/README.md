# Current user resources

Use `wqb user themes` for your account's themes. Search announcements with `wqb search theme --type message --limit 10`. Base payment requests use API version 3.0 to include the Regular and Super components.

```text
wqb user themes
wqb user messages --type ANNOUNCEMENT --limit 10
wqb platform message MESSAGE_ID
wqb user pyramid-alphas --start-date 2026-10-01 --end-date 2027-01-01
wqb user profile
wqb user consultant
wqb user simulation-settings-options
wqb user activity base-payment --user-id self --param limit=20
wqb user activity other-payment --user-id self
wqb user osmosis-summary --user-id self
wqb user osmosis-scale-status --user-id self
wqb user streak
wqb user tags --param limit=20
wqb user submission-activity --param limit=20
```

`user user-activities self` lists activity names supported by the account. Generic `--param KEY=VALUE` preserves date filters and pagination without guessing a new schema.

`osmosis-scale-status` reads status once. HTTP 204 is a normal empty terminal response. Retry-After indicates work in progress. To inspect the separate operation that starts point scaling, use `wqb user osmosis-scale --dry-run`.

To find the command for a known path, use `wqb find GET /users/self/activities/base-payment`. Use `wqb api show PATH` to inspect recorded evidence.
