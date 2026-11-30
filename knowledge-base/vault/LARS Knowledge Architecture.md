# LARS Knowledge Architecture

**Evidence status:** User-provided project design

## Summary

Embedding-free, LLM-guided navigation over linked Markdown pages for the initial prototype.

## Details

- Raw documents are stored separately; structured notes are placed in wiki/.
- Main agent can read index.md and decide which linked pages to read next.
- The simple read_wiki_page function returns text; navigation decisions remain with the main agent.
- Automatic raw-to-wiki generation is a later implementation step.

## Related pages

- [[LARS Agent Architecture]] - Specialist delegation
- [[LARS]] - Project overview
- [[Knowledge Gaps]] - Evidence boundaries

## Limits and open questions

No vector store or embedding index is needed for this test. Real deployment needs access control, traversal budgets and validated incremental updates.

## Source references

- S09: `09-lars-project-intake.md` in raw/; user-provided project discussion. Captured 2026-11-27.
