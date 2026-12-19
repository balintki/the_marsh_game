---
name: code-architecture
description: Guidelines for writing and structuring code in this project (clean code, testability, maintainability, simplicity, design patterns where reasonable) and for keeping docs/ARCHITECTURE.md up to date. Use whenever writing, refactoring, or reviewing code, adding modules/classes, or making design decisions.
---

# Code Architecture

Apply these principles whenever you write or change code in this project.

## Principles

1. **Simplicity first.** Choose the simplest design that solves the current problem. Don't add abstractions, layers, or configurability for hypothetical future needs. Three similar lines beat a premature abstraction.
2. **Clean code.**
   - Descriptive names; code should read without comments. Comment only the *why*, never the *what*.
   - Small functions/classes with a single responsibility.
   - Avoid deep nesting (use early returns), magic numbers, and duplicated logic.
   - Prefer explicit over clever. Use type hints.
3. **Testable by design.**
   - Keep game/domain logic pure and separate from I/O (printing, input, randomness, files, time).
   - Inject dependencies (e.g. a random generator, a player input source) instead of hard-coding them.
   - Prefer functions and small objects that can be tested without heavy setup or mocking.
   - Write or update tests alongside new behaviour.
4. **Easy to maintain.**
   - Clear module boundaries; dependencies point one way (domain must not depend on UI/infrastructure).
   - Keep related code together; keep modules cohesive and small.
   - Make illegal states hard to represent (enums, dataclasses, validation at the boundaries).
5. **Design patterns where reasonable.**
   - Use a pattern only when it removes real complexity or duplication (e.g. Strategy for swappable AI/player behaviour, Factory for building decks/cards, Observer for game events, State for turn phases).
   - Never apply a pattern just to apply it. If a plain function or dataclass does the job, use that.
   - Name the pattern in the architecture doc when used, with the reason.

## Architecture document: `docs/ARCHITECTURE.md`

Maintain a single architecture file at `docs/ARCHITECTURE.md`. Create it the first time something architecturally relevant is written.

**Update it only when a change is relevant to the overall architecture**, for example:
- A new module, package, or layer, or a change to responsibilities/boundaries between them.
- A design pattern introduced, changed, or removed, including *why* it was chosen and what alternative was rejected.
- A significant technical decision (data model, how state flows, how randomness/I/O is isolated, key dependencies).

**Do not update it for** bug fixes, small features inside an existing structure, renames, formatting, or test-only changes.

Keep the document short and current. Suggested structure:

```markdown
# Architecture

## Overview
One short paragraph: what the system is and how it is organised.

## Structure
Packages/modules and the responsibility of each; allowed dependency directions.

## Design decisions
### <Decision / pattern name>
- **Where:** module(s) involved
- **Why:** the problem it solves
- **Alternatives considered:** and why not chosen
```

When a decision changes, edit the existing entry rather than appending history. Remove entries that no longer apply.

## Workflow

1. Before coding, skim `docs/ARCHITECTURE.md` (if it exists) and follow its structure and decisions.
2. Implement with the principles above, with tests.
3. After coding, ask: "Did this change the overall architecture?" If yes, update the doc. If no, leave it alone.
