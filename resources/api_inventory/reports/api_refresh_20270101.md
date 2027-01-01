# BRAIN API and native command review, 2027-01-01

The inventory grew from 127 to 151 platform paths since the September 2026 snapshot. The 24 additions include concrete routes previously represented by templates. Sources include the BRAIN API tutorial, calls made by the platform client, and targeted signed-in GET and OPTIONS requests. The client source and added paths appear in `latest_refresh` in the packaged inventory.

The [native command index](BUSINESS_CLI_COVERAGE.md) maps 199 method and path combinations directly. Two historical message feeds use `user messages --type ANNOUNCEMENT` and `user messages --type NOTIFICATION`. The registry's 389 method entries also include HEAD, OPTIONS, historical methods and operations advertised in Allow headers. Access depends on the account, resource and competition.

## Changes since the last inventory

| Task | Native command |
| --- | --- |
| Account themes and announcement search | `wqb user themes`, `wqb search theme --type message --limit 10` |
| Read a message or preview a read-state change | `wqb platform message ID`, `wqb platform mark-read ID --dry-run` |
| Portfolio impact and turnover | `wqb alpha compare ID`, `wqb alpha team-compare TEAM ID`, `wqb alpha competition-compare CUP ID`, `wqb alpha turnover ID` |
| Quarterly Genius ranking | `wqb consultant boards genius --date 2026-10-01 --aggregate user --limit 10` |
| Prompt submissions | `wqb competition spc submissions`, `wqb competition spc submission-options` |
| File competitions | `wqb competition submissions CUP`, `wqb competition upload --help` |
| Agreements, teams and lists | `wqb platform agreement ID`, `wqb team get ID`, `wqb tag get ID` |
| Payment components | `wqb user activity base-payment` sends the version 3.0 Accept header |
| Super Alpha pool | `wqb simu super-selection --help` shows selection, scope and paging options |

SPC collection metadata now requires `modelFamily` and allows 100,000 characters in `sampleOutput`. Read current choices from the account using `submission-options`. Older probe bodies retain the fields observed at the time.

## Verification

Signed-in reads returned HTTP 200 for themes, announcements, notifications, a message, Genius rankings, base payments, user profile and consultant information, SPC prompts and options, a team list, tag details, agreement documents, competition images, a data field, Super selection, Alpha turnover and tutorial, and a portfolio comparison for an unsubmitted Alpha. Online forum identity, comment list, individual comment and Help Center search also returned 200.

The personal comparison returned 400 for an already submitted Alpha. The tested file competition returned 403 for its submissions list. The Alpha list returned both 200 and 500, including different responses for the same filters. The CLI propagates the failed request and its HTTP status. The new write paths were checked with offline previews and mocked transport. Other client-derived routes, including team-specific and competition-specific portfolio comparisons, still need an eligible live resource to verify their response.
