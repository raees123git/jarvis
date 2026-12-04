---
name: knowledge-retrieval
description: Retrieve and assess relevant organizational knowledge before answering company-related requests or searching for specialized agents.
---

# Knowledge Retrieval Skill

## Purpose

Find and use relevant information in the organizational knowledge base. Decide
whether that information is sufficient to answer the user's request accurately,
and clearly preserve any unresolved facts or limitations.

## When to use

Use this skill for questions or tasks involving the organization, its products,
teams, policies, projects, processes, or recorded decisions.

Do not use it for requests unrelated to organizational knowledge. Do not read
the knowledge base simply to satisfy a process requirement when no relevant
information is expected.

## Required workflow

1. Identify the user's questions and the specific facts needed to answer them.
2. Use `read_knowledge_base` to retrieve relevant pages. Start with `index` if
   you are unsure where the information is located; otherwise, read the
   relevant page directly.
3. Follow relevant `[[Page Name]]` links to gather enough context. Read only
   pages needed for the request, and reuse content already retrieved during
   this request instead of reading the same page again.
4. Check the pages' evidence notes, limitations, and open questions. Separate
   confirmed information from proposals, assumptions, and unknowns.
5. Compare the retrieved information with every material part of the request:
   - If it is sufficient for an accurate answer, answer directly from the
     retrieved information. Do not search for or create an agent solely because
     the task sounds complex.
   - If it is insufficient, retain the verified facts and state what is
     missing. Only after completing retrieval, continue to the main agent's
     specialized-agent workflow if the remaining task needs that guidance.
6. If the answer requires current or external facts, use an appropriate
   research tool and distinguish external findings from organizational
   knowledge. An agent cannot fill gaps in company-specific facts.
7. Never invent missing organizational details. If a gap cannot be resolved,
   explain it clearly in the response.

## Completion criteria

Retrieval is complete when the relevant pages have been checked, enough
context has been gathered to assess sufficiency, and material knowledge gaps
are recorded. Avoid exhaustive browsing when those criteria are met.
