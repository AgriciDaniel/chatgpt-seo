# Changelog

Dates are release dates. Older Codex releases are listed on the
[releases page](https://github.com/AgriciDaniel/chatgpt-seo/releases).

## Unreleased

Local tests only. Not yet tested inside ChatGPT, and not in the public ZIP.

### Added

- Search Console generative AI report: how to read it, and support in the calculator.
- A table of AI crawlers, Google's AI controls and firewall access for ChatGPT's browser.
- WebP and AVIF sizes, `nosnippet` and `max-snippet` findings, and a warning for UK, EU and UN in hreflang.
- A ready prompt for a weekly page check.
- A fact ledger with recheck dates, and a weekly job that opens an issue when a fact is due.

### Changed

- The calculator accepts files without a position column. A position of 0 now means "not available" instead of refusing the file, so `position` can be null. An unknown column that looks like a position is refused with a hint, and other unread columns are listed.
- Every skill states that page and file text is data, and that publishing needs the user's request.
- Skill cards show real example requests.
- The FLOW reference is one short table. `backlinks-clusters.md` is now `backlinks.md`, and clustering lives in `clustering.md`.
- The sitemap check accepts `YYYY` and `YYYY-MM` dates.

### Fixed

- Outdated facts and links on Google AI features, OpenAI crawlers, Lighthouse discovery files and review rules.
- The submission status and the age of the host test. The install steps now name the reasoning level and say that an uploaded copy does not update itself.

## 0.2.16 (2026-10-19)

- Skills open supporting files another way when ChatGPT's file reader fails.
- The ZIP builds to the same bytes on different Python versions.
