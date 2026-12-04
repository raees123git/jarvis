---
name: agent-creation
description: Create reusable specialized-agent instruction files when the user requests an agent or a complex task has no suitable existing agent.
---

# Agent Creation Skill

## Purpose

Create and verify reusable Markdown instruction files for specialized agents.
An agent is task-specific guidance for the main agent; it is not a separate
model, an executable tool, or a substitute for completing the user's task.

## When to use

Use this skill when:

- The user explicitly asks to create a specialized agent.
- The main agent's workflow determines that a complex task needs specialized
  guidance and no existing agent is suitable.

Do not create an agent for a simple request, a task already covered by an
existing suitable agent, or a one-off task that does not need reusable
instructions.

## Required workflow

1. Understand the intended reusable responsibility, users, scope, and expected
   outcomes. Ask the user for clarification if a key requirement is ambiguous.
2. Call `list_agents` and inspect relevant results with `agent_content`.
   Reuse a suitable existing agent instead of creating a duplicate.
3. Design an agent for a repeatable category of work, not just the current
   request. Keep its scope and limits explicit.
4. Write a self-contained Markdown document covering:
   - **Identity:** role and specialization.
   - **Purpose:** objectives and responsibilities.
   - **Scope:** when to use and when not to use the agent.
   - **Required Context:** information and prerequisites needed.
   - **Capabilities:** supported tasks and methods.
   - **Workflow:** actionable, ordered steps.
   - **Guidelines:** constraints, quality standards, and best practices.
   - **Expected Output:** format, structure, and quality expectations.
   - **Validation:** checks for accuracy and completeness.
   - **Examples:** practical examples where they add clarity.
5. Choose a descriptive lowercase kebab-case filename ending in `.md`.
   Use `agent_saver` to save the complete document; do not overwrite existing
   files or claim success if saving returns an error.
6. After a successful save, call `agent_content` with the saved filename.
   Confirm the stored instructions are complete and match what you intended.
7. Report the created agent's filename and concise purpose. Then continue with
   the user's task, applying the new instructions as appropriate.

## Quality and safety rules

- Make instructions specific, actionable, and independently understandable.
- Keep agent guidance separate from the main system prompt and from skills.
- Do not include secrets, confidential data, temporary task details, invented
  facts, or capabilities the platform does not provide.
- Use available tools and reliable context; distinguish verified facts from
  assumptions and identify important limitations.
- Ensure instructions remain subordinate to system and user instructions.
- If an agent cannot be saved or verified, explain the failure clearly and do
  not represent the creation as successful.