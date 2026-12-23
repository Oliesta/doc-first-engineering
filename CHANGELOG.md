# Changelog

Dated entries, one per commit or pull request, grouped by merge date (UTC), newest first. No version or sequence numbers: see the Changelog Rules in Section 6 of the [standard](plugins/doc-first-engineering/skills/doc-first-engineering/references/standard.md).

## 2026-12-23

- Changelog entries are dated, one per pull request or commit, with no version or sequence numbers. Standard 1.3 adds the Changelog Rules, a changelog check in the review standard, a Changelog Entry field in the change description template, and a glossary entry. The skill, website and PDF follow, and `scripts/build-pdf.py` rebuilds the PDF from the Markdown.

## 2026-11-28

- Add Google Search Console verification for the website.

## 2026-11-27

- Publish the standard as a website at https://oliesta.github.io/doc-first-engineering/, built from the Markdown by `scripts/build-site.py`, with a sitemap and search metadata.

## 2026-11-08

- Skill: keep the traceability note with the linking rules.
- Standard 1.2: once an API capability is implemented and accepted, its API documentation describes only the active contract. Historical changes go to the changelog, evidence to `docs/operations/evidence/`, open decisions to the new decision register, and delivery progress to the delivery tracker. The documentation set, repository layout, ADR standard, review checklist, glossary and skill are updated to match.

## 2026-10-21

- Add author attribution in the README, standard, PDF, licenses and plugin manifests.
- Use the standard MIT license text so GitHub detects the license.
- First public release: the standard (Markdown and PDF) consolidated to Version 1.1, the skill, a Claude Code plugin marketplace and an uploadable skill zip.
