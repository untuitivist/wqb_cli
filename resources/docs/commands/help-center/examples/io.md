# Help Center File IO

Preview the article request offline.

```text
wqb help-center get 38927747787031 --locale en-us --dry-run --output preview.json
```

Omit `--dry-run` to fetch the article. Read the article from `response.body.article` in the resulting UTF-8 JSON file.

```text
wqb help-center get 38927747787031 --locale en-us --output calendar.json
```

Do not publish authenticated response bodies or add them to distribution assets.
