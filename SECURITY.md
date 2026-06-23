# Security Policy

`youtube-notes` parses transcripts and (optionally) fetches them from YouTube.

- The core does **no network access**; only the optional `[youtube]` extra makes
  outbound requests.
- Transcript files you pass in are read from disk as text — don't pipe untrusted
  paths from elsewhere without checking them.

## Reporting

Email **amarel.taylor.s@gmail.com** for any security concern rather than opening a
public issue.
