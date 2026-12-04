---
name: tool-request
description: Request a human-written tool implementation when a user task requires a capability that is not available in the current toolset.
---

# Tool Request Skill

## Purpose

Describe missing tool capabilities in a way that lets a developer implement
them safely and consistently. A request is only a specification; it does not
implement or enable a tool.

## When to use

Use this skill only when the user's requested action requires a capability
that is absent from the tools currently available to the main agent.

Do not request a tool when an existing tool can complete the action. Do not
claim that a requested action has been performed unless an available tool
actually performed it.

## Required workflow

1. Identify the exact operation the user needs and check the available tools.
2. If the capability is missing, define a reusable tool with:
   - a unique `snake_case` name suitable for a Python function;
   - a short summary and purpose;
   - a precise description of behavior, constraints, and failure cases;
   - a JSON Schema object for inputs, including types and required fields;
   - a JSON Schema object for the expected output;
   - side effects, permissions, and any required user confirmation.
3. Do not include credentials or secrets in the specification. For external
   services, describe the required authentication configuration without
   requesting secret values from the user or storing them in the request.
4. Call `request_tool` once with the complete specification. Do not create
   duplicate requests or repeatedly call it if the result says the request
   already exists.
5. Tell the user the capability is pending human implementation and approval.
   Clearly state that the requested action has not yet been performed.
6. After a developer implements and registers the Python function, the tool
   must be marked implemented in the tools page before it becomes available to
   the main agent. Use it only after it appears among the available tools.

## Example

For a request to email a generated result, a suitable specification could
describe a `gmail_send_email` tool with recipient, subject, and body inputs,
an output containing a message identifier and delivery status, and a side
effect stating that it sends an external email. Do not send the email or claim
it was sent while this capability is pending.
