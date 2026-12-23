# Security Policy

`youtube-notes` parses transcripts and (optionally) fetches them from YouTube.

- The core does **no network access**; only the optional `[youtube]` extra makes
  outbound requests.
- Transcript files you pass in are read from disk as text — don't pipe untrusted
  paths from elsewhere without checking them.

## Reporting

Use [GitHub's private report form](https://github.com/Amarel-Taylor-Scott/youtube-notes/security/advisories/new) for any security concern rather than opening a
public issue.
