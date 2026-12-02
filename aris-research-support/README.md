# ARIS literature support

Helper bundle for research-lit, arxiv, semantic-scholar, openalex, citation-audit,
citation-crosscheck, and research-wiki. Copy this directory and shared-references
next to those skill directories when installing from daily-skills. Each SKILL.md
explains per-invocation helper resolution. Existing ~/.aris/repo is preserved.

The Python helpers use the standard library except openalex_fetch.py, which uses
requests. Search services may impose rate limits; no credentials are bundled.
Citation-audit additionally needs an available independent reviewer route.

See UPSTREAM.md and LICENSE for the pinned source and license.
