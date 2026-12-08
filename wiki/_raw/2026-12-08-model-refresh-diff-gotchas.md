---
title: "Model refresh: telling real vendor-page changes from format noise"
category: skills
tags:
  - topic/bench-router
  - model-selection
  - prompting
summary: "Vendor .md endpoints changed format, so raw diffs against old captures overstate changes; check quoted rows instead, and read full unmatched names from snapshot.json."
tier: supporting
related: []
extends: null
contradicts: null
superseded_by: null
capture_source: claude-session
project: "bench-router"
base_confidence: 0.75
lifecycle: draft
lifecycle_changed: 2026-12-08
provenance:
  extracted: 0.85
  inferred: 0.15
sources:
  - "bench-router session (2026-12-08)"
---

## Raw diffs against old prompting captures are mostly format noise

**Behavior:** A whole-file diff of the current Anthropic prompting `.md` endpoints against their 2026-10-24 captures showed 187–229 changed lines. The Gemini prompting page showed 1,153 changed lines.

**Explanation:** The endpoints now add YAML frontmatter and absolute links, and use `*` bullets. The Gemini page moved from ai.google.dev to the aistudio `.md` endpoint, which adds Markdoc `{% %}` tags and hard line wraps. The 10-24 captures were excerpts in blockquotes. The real text changes were three small edits: Sonnet/Haiku 5.5 "e.g. … via sudo" → "for example, … through sudo", "docs or" → "docs, or", and Gemini "2.5 and 3 series" → "3 and 4 series".

**Workaround / Pattern:** Check whether each `guidelines.toml` `when`/`text`/`role`/`strategy` quote still appears in the current page after flattening whitespace and dropping `> ` markers and line-leading bullets. Recapture only the pages where a quote is missing. Do not delete `**` while normalizing: it breaks matching on "**Label:** text". Then run `python3 -m unittest -k test_v109 -k test_v118 test_p0`. There is no `TestP0` class, so a dotted test ID fails.

**Confirmed by:** test_v109/v118 passed against the new captures; full suite 375 OK.

## `bench-router status` shows only 20 unmatched names

**Behavior:** `unmatched_sample` lists only the first 20 names per source, so an alias candidate can be missing from it.

**Workaround / Pattern:** Read the full list from `~/.cache/bench-router/snapshot.json` → `unmatched[source]`. On 2026-12-08, TB's "Fable 5.1" was unmatched even though the user's profiles include `claude-fable-5-1`. This needs a user-level alias; the bundled defaults do not profile 5.1.

**Notes:** The prompt-guidance changes did not change routing. Only the top-level `version` was bumped (2026-12-08.1); vendor `revision` values were not. ^[inferred] The `version` bump lets the installed CLI's `prompt-guidance` output be checked against the checkout.
