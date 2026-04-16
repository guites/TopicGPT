# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

[Extract from feature spec: primary requirement + technical approach from research]

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: [Python 3.11 unless intentionally changed]  
**Primary Dependencies**: [e.g., openai, scikit-learn, hdbscan, sentence-transformers, plotly]  
**Storage**: [N/A or specific persisted artifacts]  
**Testing**: [existing automated coverage in `test/` and any added targeted checks]  
**Target Platform**: [cross-platform Python package or NEEDS CLARIFICATION]
**Project Type**: [Python library]  
**Performance Goals**: [domain-specific, e.g., 1000 req/s, 10k lines/sec, 60 fps or NEEDS CLARIFICATION]  
**Constraints**: [domain-specific, e.g., <200ms p95, <100MB memory, offline-capable or NEEDS CLARIFICATION]  
**Scale/Scope**: [domain-specific, e.g., 10k users, 1M LOC, 50 screens or NEEDS CLARIFICATION]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [ ] Public API impact is identified for every affected class, method,
      constructor, return type, and in-place mutation path in `src/topicgpt/`.
- [ ] Provider boundaries are explicit: OpenAI/Azure or other model-provider
      changes stay isolated behind documented configuration and error handling.
- [ ] Reproducibility expectations are defined for any stochastic, embedding,
      clustering, prompting, or topic-mutation behavior changes.
- [ ] Automated tests are planned for every bug fix and user-visible behavior
      change; omissions are limited to pure documentation edits.
- [ ] README, `docs/`, and `examples/` impact has been identified and scoped
      wherever installation, configuration, or workflow semantics change.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
src/
└── topicgpt/
    ├── TopicGPT.py
    ├── Client.py
    ├── TopicPrompting.py
    ├── TopicRepresentation.py
    ├── Clustering.py
    └── ...

test/
├── TestTopicGPT_init_and_fit.py
├── TestTopicGPT_prompting.py
└── TestPackage/

examples/
└── *.ipynb

docs/
├── source/
└── build/
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above]

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
