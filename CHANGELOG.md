# Changelog

## 0.1.1

Quote validation steward fix. Leader quotes must now be nonempty
literal substrings of the corresponding fetched pages, at most 240
characters and never truncated. Validators independently fetch both
pages and reject leader quotes absent from their fetched text, in
addition to verdict agreement. Added tests proving invented quotes
are rejected and exact quotes accepted.

## 0.1.0

First release. Two page promise versus release audit with LLM verdict,
reasoning, and evidence quotes stored on chain. Live demo renders all
audits from Studio Next. Three seeded sample audits.
