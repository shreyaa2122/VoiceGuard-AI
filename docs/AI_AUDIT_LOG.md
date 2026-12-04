# AI Assistance Audit Log

Rule for this file: only record things that **actually happened** and that the candidate has personally verified.
Entries marked `DRAFT – CANDIDATE TO VERIFY` were written by the AI assistant from the session transcript;
confirm they match what you saw before submitting.

## Tools used
| Tool | Purpose |
|------|---------|
| Claude (Anthropic) | Scaffolding, code generation, test design, documentation drafts |
| [TODO: add any other tool you actually use] | |

## Incidents: AI suggestion contained a bug or wrong assumption

### Incident 1 – Shell brace expansion assumed to work (Phase 1)  `DRAFT – CANDIDATE TO VERIFY`
- **Date/phase:** Phase 1, scaffolding.
- **AI suggestion:** Directory creation commands using brace expansion, e.g. `mkdir -p tests/{unit,integration,invariants,adversarial,performance}`.
- **What was wrong:** The assumption was that the execution shell was `bash`. It was a POSIX `sh`, which does not expand braces. Instead of five directories, the command created **one directory literally named `{unit,integration,...}`**.
- **How it was diagnosed:** The next command in the same script (`touch tests/unit/__init__.py`) failed with "No such file or directory". Listing the tree with `find` then showed the stray literal-brace directories.
- **Correction:** Removed the stray directories, re-created each directory with an explicit loop (`for d in ...; do mkdir -p "$d"; done`), and re-listed the tree to confirm only the intended directories remained.
- **Lesson:** Do not assume shell features; verify the tree after generating it.
- **Severity:** Low (caught immediately, no code affected). Replace or supplement with a more substantive incident if one occurs in later phases.

### Incident 2 – (reserved) 
[TODO: record genuine incidents from Phases 2–8 here as they occur: what the AI suggested, how you found it was wrong, the fix, the test that now guards it.]

## Unverified assumptions made by the AI (not bugs yet)
- Docker image tags (`python:3.12-slim-bookworm`, `node:22-alpine`, `nginx:1.27-alpine`) were chosen from memory.
  Docker was **not available** in the Phase 1 sandbox, so the Dockerfile and compose file have **not been build-tested**.
