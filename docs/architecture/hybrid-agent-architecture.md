# AgenticOps — Hybrid Agent Architecture

## 1. Objective

Combine deterministic Python routing with flexible reasoning from a local Apertus language model.

## 2. Architecture

```mermaid
flowchart TD
    U["User request"] --> R["Intent router"]
    R -->|"Recognised"| T["Tool registry"]
    R -->|"Unknown"| L["Apertus LLM"]
    L --> T
    T --> E["Execute Python function"]
    E --> O["Return results"]
```

## 3. Component responsibilities

| Component | Responsibility |
|---|---|
| Intent router | Recognises known request patterns |
| SystemAgent | Coordinates routing and execution |
| Apertus | Handles requests not recognised by the router |
| Tool registry | Defines permitted capabilities |
| Ubuntu integration | Retrieves system information |

## 4. Why hybrid routing?

The original architecture relied on the LLM to select every tool. This was inefficient for predictable requests and occasionally produced incorrect selections.

The hybrid design uses deterministic Python routing first and Apertus as a fallback.

## 5. Security boundary

The tool registry is an allowlist. It rejects unregistered tool names and unexpected argument names.

This is not yet a complete security sandbox. Comprehensive type validation, permission levels, approvals and audit logging remain future work.

## 6. Request lifecycle

1. Receive the user request.
2. Attempt deterministic classification.
3. Execute a recognised tool directly.
4. If no pattern matches, ask Apertus to select a tool.
5. Validate the selection.
6. Execute through the registry.
7. Return the result.

## 7. Engineering trade-offs

| Approach | Advantage | Limitation |
|---|---|---|
| Deterministic routing | Fast and predictable | Limited pattern coverage |
| LLM fallback | Flexible interpretation | Model may select incorrectly |
| Tool allowlist | Restricts available capabilities | Not a complete sandbox |

## 8. Next milestones

- Test fallback against live Apertus.
- Introduce multi-tool investigation.
- Add parameter type and range validation.
- Add result interpretation and verification.
- Introduce permission controls and audit logs.

## 9. Technical interview questions

1. Why separate the intent router from the tool registry?
2. What happens when the router returns None?
3. Why is an allowlist not a complete security sandbox?
4. How would you investigate a problem using multiple tools?

---

*AgenticOps — Architecture documentation.*
