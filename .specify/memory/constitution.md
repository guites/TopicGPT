<!--
Sync Impact Report
Version change: template -> 1.0.0
Modified principles:
- template principle 1 -> I. Stable Python Library API
- template principle 2 -> II. Provider Isolation & Explicit Configuration
- template principle 3 -> III. Reproducible Topic Workflows
- template principle 4 -> IV. Test-Backed Public Behavior
- template principle 5 -> V. Documentation & Example Parity
Added sections:
- Operational Constraints
- Development Workflow
Removed sections:
- None
Templates requiring updates:
- ✅ /home/glb/Projects/TopicGPT/.specify/templates/plan-template.md
- ✅ /home/glb/Projects/TopicGPT/.specify/templates/spec-template.md
- ✅ /home/glb/Projects/TopicGPT/.specify/templates/tasks-template.md
- ⚠ pending /home/glb/Projects/TopicGPT/.specify/templates/commands/*.md (directory not present in this repository)
Follow-up TODOs:
- None
-->
# TopicGPT Constitution

## Core Principles

### I. Stable Python Library API
TopicGPT MUST remain a Python-library-first project. Any change that alters a
public class, constructor, method, argument, return shape, or documented
in-place behavior in `src/topicgpt/` MUST be treated as an API change, called
out in the spec, and reflected in tests and documentation within the same
change. Backward-incompatible API changes require an explicit migration note
and a coordinated versioning decision before implementation. Rationale: users
adopt TopicGPT as a reusable package, so silent API drift is a product defect.

### II. Provider Isolation & Explicit Configuration
All LLM-provider behavior MUST flow through explicit configuration and isolated
client boundaries. New features MUST not hide OpenAI or Azure requirements in
global state, undocumented environment coupling, or ad hoc request logic.
Provider-specific parameters, authentication inputs, and failure modes MUST be
documented in specs and surfaced in code paths that callers can reason about.
Rationale: TopicGPT depends on external model providers, and that dependency
must stay inspectable, replaceable, and debuggable.

### III. Reproducible Topic Workflows
Topic creation, refinement, merging, splitting, and inspection workflows MUST
be reproducible to the extent the underlying algorithms and providers allow.
Changes to stochastic or model-driven behavior MUST define how reproducibility
is controlled, what nondeterminism remains acceptable, and how users inspect
the resulting topics, documents, and top words. Mutating topic state in place
MUST always be explicit in the API and documentation. Rationale: topic
modelling is only useful when results and transformations can be understood and
rechecked.

### IV. Test-Backed Public Behavior
Every bug fix and every user-visible behavior change MUST add or update
automated tests at the lowest meaningful level before the work is considered
complete. Changes to public APIs, prompt-to-tool routing, topic mutation
workflows, provider integrations, or packaging behavior MUST include tests that
exercise the affected behavior directly. Tests MAY be omitted only for pure
documentation changes with no executable impact. Rationale: the package spans
algorithmic logic and external API calls, so regressions must be caught where
they are introduced.

### V. Documentation & Example Parity
Any change that affects installation, configuration, public APIs, notebooks,
topic workflow semantics, or user-facing output MUST update the relevant
documentation in `README.md`, `docs/`, and `examples/` in the same change when
those surfaces are impacted. Example code MUST match the supported API shape
and configuration model. Rationale: TopicGPT is learned and evaluated through
its docs and notebooks as much as through its code, so stale examples are
product bugs.

## Operational Constraints

- The supported implementation target is Python 3.11 unless the spec explicitly
  expands or changes the support matrix.
- Features MUST preserve installation as a standard package rooted at
  `src/topicgpt/` and MUST justify any dependency additions in terms of user
  value, package weight, and maintenance cost.
- Networked LLM calls, embeddings, and long-running computations MUST expose
  clear configuration requirements and predictable failure handling; hidden
  retries or silent fallback behavior are not allowed.
- Visualization, notebooks, and docs assets MUST remain optional consumers of
  the core library rather than coupling the package to a GUI-only workflow.

## Development Workflow

1. Specifications MUST describe the affected public API, provider boundary,
   reproducibility expectations, and documentation/example impact before
   implementation begins.
2. Plans MUST pass a constitution check that covers API compatibility, provider
   isolation, reproducibility, required tests, and docs/example updates.
3. Tasks MUST be organized so each user story can be implemented and validated
   independently, with explicit test tasks for any public behavior change.
4. A change is not complete until code, tests, and affected documentation are
   consistent and the resulting behavior is demonstrated through the appropriate
   automated checks.

## Governance

This constitution supersedes informal development habits for TopicGPT. Every
specification, plan, task list, review, and release decision MUST be evaluated
against it.

Amendments require: (1) the proposed constitutional text, (2) the expected
impact on templates or workflow, and (3) a semantic versioning decision for the
constitution itself. Constitution versioning follows semantic versioning:
MAJOR for incompatible governance changes or principle removals, MINOR for new
principles or materially expanded requirements, and PATCH for clarifications
that do not change enforcement.

Compliance reviews MUST happen at plan approval and again before implementation
is considered complete. Any justified exception MUST be documented in the plan's
Complexity Tracking section and resolved or explicitly accepted before merge.

**Version**: 1.0.0 | **Ratified**: 2026-04-16 | **Last Amended**: 2026-04-16
