---
title: >-
  Unicode UAX #24, Unicode FAQ and IETF BCP 47: script is not language
category: references
tags: [source, language-identification, standards]
sources:
  - "url:https://www.unicode.org/reports/tr24/"
  - "url:https://www.unicode.org/faq/basic_q.html"
  - "url:https://www.rfc-editor.org/rfc/rfc5646"
source_url: "https://www.unicode.org/reports/tr24/"
created: 2026-12-03T00:48:32Z
updated: 2026-12-03T00:48:32Z
as_of: 2026-12-03
summary: >-
  Unicode and IETF treat script and language as separate properties: one language can use several scripts and one script serves many languages.
provenance:
  extracted: 0.9
  inferred: 0.1
  ambiguous: 0.0
base_confidence: 0.67
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-03-design-authority-excerpts|2026-12-03-design-authority-excerpts]]"
---

# Unicode UAX #24, Unicode FAQ and IETF BCP 47: script is not language

UAX #24 Revision 41 (Unicode 18.0.0, 2026-08-28), the Unicode Basic FAQ, and RFC 5646 (BCP 47).

## Key claims

- "The writing system for a language occasionally employs more than one script"; Japanese "uses four scripts." ^[extracted]
- "The Unicode Standard encodes scripts used for writing languages, rather than languages"; the Latin script serves "thousands of different languages." ^[extracted]
- Common and Inherited characters "do not indicate which scripts a character is used with." ^[extracted]
- BCP 47 tags carry language and script as separate subtags (for example "sr-Latn"). ^[extracted]

## Limitations

Neither standard prescribes a language-identification method. UAX #24 was read only through §2.3. ^[extracted]

## Related

- [[synthesis/Research: Authoritative Grounds for bench-router Design Rules]]
- [[concepts/evaluation-comparability-and-uncertainty]]
- [[concepts/routing-design-provenance]]

## Sources

- [[_raw/_archived/2026-12-03-design-authority-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
