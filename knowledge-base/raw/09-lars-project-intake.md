# LARS project design discussed with the user

Source ID: S09
Origin: user-provided project discussion
Captured: 2026-11-27

Type: paraphrased intake note; not an original document or approved internal record.

LARS is being prototyped as a main LLM orchestrator. It lists existing specialist agents, creates a new Markdown-defined agent when necessary and delegates tasks through an agent runner. The proposed knowledge feature uses a raw/ folder and a linked wiki/ folder. The main agent starts from index.md and chooses subsequent pages through a read_wiki_page tool, without embeddings or a vector store for this prototype.
The current test uses a manually prepared wiki. Automated raw-to-wiki maintenance is a planned later component. The project discussion favors MongoDB for persistent specialist definitions; the wiki is separate and file-based for initial testing. These are project design decisions, not claims about production deployment.
