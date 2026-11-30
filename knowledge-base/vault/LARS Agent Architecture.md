# LARS Agent Architecture

**Evidence status:** User-provided project design

## Summary

Main LLM orchestration with dynamically created Markdown-defined specialists.

## Details

- Existing workflow: list agents, build a specialist if needed, then run the selected agent.
- Specialist instructions and company knowledge are separate concerns.
- MongoDB is the planned persistence layer for specialist definitions; the initial wiki uses files.

## Related pages

- [[LARS]] - Project overview
- [[LARS Knowledge Architecture]] - Knowledge tool and traversal

## Limits and open questions

This is the discussed design; actual current repository code and production behavior are not verified here.

## Source references

- S09: `09-lars-project-intake.md` in raw/; user-provided project discussion. Captured 2026-11-27.
