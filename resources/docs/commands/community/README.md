# community

Online access to https://support.worldquantbrain.com/hc/zh-cn/community.

Use list, topics, topic, get, comments, search, user-posts or user-comments for live reads. Results retain the JSON body, HTTP status, pagination and retry information. --param adds native query parameters; --output writes JSON.

```text
wqb community list --sort updated_at --limit 10
wqb community list --topic 18910956638743 --limit 10
wqb community get 41706827651991
wqb community comments 41706827651991
wqb community comment POST_ID COMMENT_ID
wqb community me
wqb community search wqb_cli --sort created_at
wqb community user-posts me
wqb community api stats
wqb community api show /api/v2/community/posts.json
wqb community api params /api/v2/community/posts.json
wqb find GET /api/v2/community/posts.json
```

The packaged registry is resources/community_api/api_inventory.json. Native API access and high-level commands use one CommunityClient; sqlitecom sync reuses it. Forum topics are sections; forum posts are the legacy database's forum_topics rows.

Authentication reuses BRAIN credentials/cookies, follows support SSO with HTML request headers, and preserves cookie domains in a separate forum session. --config selects the BRAIN authentication configuration. Expired sessions have bounded renewal; read requests honor Retry-After with a bounded wait budget.

## Scheduled sync

`wqb community auto-sync enable` schedules the first update in 24 hours. Choose one of these schedules. Each `enable` replaces the previous schedule and its options for the current OS user.

```text
wqb community auto-sync enable
wqb community auto-sync enable --interval 6h
wqb community auto-sync enable --at 08:30 --topic 18910956638743
wqb community auto-sync enable --interval 30m --sqlite "data/forum.sqlite3" --unattended
wqb community auto-sync status
wqb community auto-sync disable
```

- Use `--interval` for elapsed minutes, hours or days (`30m`, `6h`, `2d`, up to 31 days), or `--at HH:MM` for a daily time on the local clock. `on` and `off` are aliases for `enable` and `disable`.
- The default scope is all accessible forum sections. `--topic` selects one section. Sync uses the same database selection, saved pages, comments and incremental checkpoints as [sqlitecom sync](../sqlitecom/README.md). A new scope starts with the full index. To set an initial cutoff, first run `wqb sqlitecom sync --since 2026-01-01` with the same database and topic.
- The scheduler uses the current installation and records the absolute database path, `WQB_HOME` and any explicit `--config`, `--cookies` and `--registry` paths. Run `enable` again after moving the installation or database. The scheduled account needs access to the disk and BRAIN credentials.
- `status` reports the schedule, next due time, database, last result and log path. The latest attempt writes `~/.wqb/community-auto-sync.log`. A failed sync resumes on the next scheduled run. `disable` removes the schedule and keeps the database. All three commands accept `--output FILE`.

Windows Task Scheduler and Linux `systemd --user` run the job after sign-in, even with the terminal closed. On startup or resume, a single overdue sync covers any missed runs. To start before sign-in, use `enable --unattended`.

- On Windows, run from an elevated terminal under the same account. Enter the Windows account password in the system prompt. Task Scheduler manages the credentials.
- On Linux, `loginctl enable-linger` lets the user service manager start at boot and stay active after logout. This setting applies to all services of the current user. `--unattended` checks it. Disabling the forum timer leaves the user setting in place.

## Publish HTML and images

```text
wqb community create --html post.html --title "Research notes" --topic 18910956638743 --dry-run
wqb community create --html post.html --title "Research notes" --topic 18910956638743 --prepared-output prepared.json --output published.json
wqb community update POST_ID --html revised.html --output updated.json
wqb community image-upload chart.png --output image.json
```

Use a UTF-8 HTML body file. With `--html`, local `<img src="chart.png">` files are resolved relative to that file's directory and uploaded automatically. Matching image links are replaced too; other HTML is preserved. Images must be PNG, JPEG, GIF or WebP, at most 2,000,000 bytes each. All referenced files are checked before uploading. External images and files outside the input directory are rejected; existing forum `/hc/user_images/...` images are reused.

The default image receipt file is `post.html.assets.json`. Override it with `--assets-manifest`; it caches completed uploads by SHA-256 so a retry does not upload the same image again. Keep it with the source HTML. `--prepared-output` saves the exact JSON sent after image paths are replaced. The response includes the published post and a separate JSON GET `verification`. If that read fails, the CLI checks the saved HTML page and returns `page_verification` with title, body and image comparisons. These are separate results: a new post can be visible on its page while the JSON endpoint returns 404. Inspect the saved post URL or retry its GET; do not create it again.

HTML creation requires `--title` and `--topic` and does not notify subscribers unless `--notify-subscribers` is supplied. Update changes only supplied fields. Native JSON remains supported via `--input` or `--json`; add `--upload-images` to prepare local images in JSON input.

`--dry-run` validates files and previews requests without authentication, uploads or HTTP. Actual publishing is explicit. Writes use `user.authenticity_token` from the authenticated `/api/v2/users/me.json` response, following Zendesk's documented CSRF flow. Posts and comments do not need an HTML editor page. The Help Center sessions API's different token is not used for image uploads.

Image registration also requires the site's brand ID. Supply a verified `--brand-id` to `create`, `update` or `image-upload` to keep the complete upload path on APIs; otherwise the client retains its authenticated HTML brand lookup. A topic ID or community ID is not a substitute for a brand ID. A challenged brand lookup stops before any upload request. Image upload follows Zendesk's upload-ticket, byte-transfer and registration steps, without exposing signed URLs or copying authentication cookies to the upload host.

`create/update/delete` and comment commands never automatically resend a write, including after 429 or a timeout. Inspect the target before retrying any unknown outcome. Live verification is recorded in `resources/community_api/reports/verification.md`; it does not imply permission to use every mutation.

Local commands moved to sqlitecom in 0.6.0. community search now searches online; use sqlitecom search for the existing database. Local export/import is now sqlitecom import and merges records rather than replacing the entire database.
