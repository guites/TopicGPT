# Tasks: ChromaDB Document Embedding Support

**Input**: Design documents from `/home/glb/Projects/TopicGPT/specs/001-vector-db-embeddings/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are REQUIRED for every bug fix and every user-visible behavior change. Omit test tasks only for pure documentation edits with no executable impact.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Library code**: `src/topicgpt/`
- **Automated tests**: `test/`
- **Examples**: `examples/`
- **Documentation sources**: `docs/source/`
- Adjust generated tasks to the specific files affected by the feature plan

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and scoped change setup

- [ ] T001 Add the `chromadb` dependency to `/home/glb/Projects/TopicGPT/setup.py`
- [ ] T002 [P] Create the Chroma-backed fixture directory structure in `/home/glb/Projects/TopicGPT/test/fixtures/`
- [ ] T003 [P] Add shared test fixture helpers for Chroma-backed corpora and IDs in `/home/glb/Projects/TopicGPT/test/fixtures/chromadb_embeddings.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Define the new public document-embedding source API in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicGPT.py`
- [ ] T005 [P] Implement the ChromaDB retrieval adapter in `/home/glb/Projects/TopicGPT/src/topicgpt/ChromaEmbeddingSource.py`
- [ ] T006 [P] Implement the disk-backed document embedding store in `/home/glb/Projects/TopicGPT/src/topicgpt/EmbeddingStore.py`
- [ ] T007 Refactor shared topic/document view structures for lazy document-embedding access in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicRepresentation.py`
- [ ] T008 Preserve the current vocabulary embedding workflow explicitly in `/home/glb/Projects/TopicGPT/src/topicgpt/ExtractTopWords.py`
- [ ] T009 Add shared validation and normalization utilities for corpus IDs, embedding dimensions, and Chroma batch ordering in `/home/glb/Projects/TopicGPT/src/topicgpt/ChromaEmbeddingSource.py`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Analyze Large Corpora From Local Storage (Priority: P1) 🎯 MVP

**Goal**: Let TopicGPT analyze a full corpus from ChromaDB-backed document embeddings without loading the full document embedding matrix into RAM at once

**Independent Test**: Run `TopicGPT.fit()` against a corpus plus ordered `document_ids` whose ChromaDB document embeddings are materialized in batches, and verify that topics are produced for the full corpus without using a pickle export

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T010 [P] [US1] Add constructor and fit-path regression tests for `embedding_source="chromadb"` in `/home/glb/Projects/TopicGPT/test/TestTopicGPT_init_and_fit.py`
- [ ] T011 [P] [US1] Add package-level Chroma-backed fit regression coverage in `/home/glb/Projects/TopicGPT/test/TestPackage/TestTopicGPT_init_and_fit.py`

### Implementation for User Story 1

- [ ] T012 [P] [US1] Extend `TopicGPT.__init__` and object state for `embedding_source`, `document_ids`, and `chromadb_config` in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicGPT.py`
- [ ] T013 [US1] Implement Chroma-backed document embedding validation and disk materialization in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicGPT.py`
- [ ] T014 [US1] Adapt clustering entry points to accept the disk-backed document embedding matrix in `/home/glb/Projects/TopicGPT/src/topicgpt/Clustering.py`
- [ ] T015 [US1] Refactor topic extraction to keep document row references instead of duplicating full document embedding arrays in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicRepresentation.py`
- [ ] T016 [US1] Preserve vocabulary embedding computation on the existing OpenAI/in-memory path during Chroma-backed fits in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicGPT.py`
- [ ] T017 [US1] Update Chroma-backed usage documentation in `/home/glb/Projects/TopicGPT/README.md`
- [ ] T018 [US1] Update reference documentation for Chroma-backed fit configuration in `/home/glb/Projects/TopicGPT/docs/source/topicgpt.rst`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Reuse External Embeddings Reliably (Priority: P2)

**Goal**: Let users rerun TopicGPT analyses from the same ChromaDB document embeddings while preserving existing vocab embedding behavior and downstream topic workflows

**Independent Test**: Run two analyses against the same ChromaDB collection and verify that TopicGPT reuses stored document embeddings, still computes or accepts vocab embeddings on the current path, and supports topic inspection after fit

### Tests for User Story 2 ⚠️

- [ ] T019 [P] [US2] Add repeated-run and vocabulary-embedding regression tests in `/home/glb/Projects/TopicGPT/test/TestTopicGPT_init_and_fit.py`
- [ ] T020 [P] [US2] Add prompting and topic-operation regression tests for Chroma-backed runs in `/home/glb/Projects/TopicGPT/test/TestTopicGPT_prompting.py`

### Implementation for User Story 2

- [ ] T021 [P] [US2] Update topic prompting to resolve document embeddings through shared backing storage in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicPrompting.py`
- [ ] T022 [US2] Update `visualize_clusters()` and related topic accessors for Chroma-backed document storage in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicGPT.py`
- [ ] T023 [US2] Keep `save_embeddings()` and direct/pickle embedding workflows backward compatible in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicGPT.py`
- [ ] T024 [US2] Document the unchanged vocabulary embedding scope and Chroma-backed rerun behavior in `/home/glb/Projects/TopicGPT/docs/source/index.rst`
- [ ] T025 [US2] Add or update a Chroma-backed example workflow in `/home/glb/Projects/TopicGPT/examples/`

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Detect Storage and Coverage Problems Early (Priority: P3)

**Goal**: Fail fast on invalid ChromaDB document embedding coverage without producing misleading topic results

**Independent Test**: Attempt analyses with missing IDs, duplicate IDs, invalid dimensions, and unavailable Chroma collections and verify that TopicGPT stops with clear user-facing validation failures before final topics are produced

### Tests for User Story 3 ⚠️

- [ ] T026 [P] [US3] Add coverage-failure regression tests for missing, duplicate, and invalid Chroma records in `/home/glb/Projects/TopicGPT/test/TestTopicGPT_init_and_fit.py`
- [ ] T027 [P] [US3] Add package-level validation failure coverage in `/home/glb/Projects/TopicGPT/test/TestPackage/TestTopicGPT_init_and_fit.py`

### Implementation for User Story 3

- [ ] T028 [P] [US3] Implement corpus coverage reporting and validation failure objects in `/home/glb/Projects/TopicGPT/src/topicgpt/ChromaEmbeddingSource.py`
- [ ] T029 [US3] Surface Chroma configuration and coverage failures through the public fit workflow in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicGPT.py`
- [ ] T030 [US3] Ensure invalid Chroma-backed analyses do not proceed into topic extraction or topic prompting in `/home/glb/Projects/TopicGPT/src/topicgpt/TopicRepresentation.py`
- [ ] T031 [US3] Document failure modes and troubleshooting guidance in `/home/glb/Projects/TopicGPT/docs/source/topicgpt.rst`

**Checkpoint**: All user stories should now be independently functional

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T032 [P] Run and stabilize the full relevant regression suite in `/home/glb/Projects/TopicGPT/test/`
- [ ] T033 Clean up temporary working-file lifecycle and resource release behavior in `/home/glb/Projects/TopicGPT/src/topicgpt/EmbeddingStore.py`
- [ ] T034 [P] Review README, docs, and examples for consistent terminology around ChromaDB document embeddings versus OpenAI vocabulary embeddings in `/home/glb/Projects/TopicGPT/README.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel where file ownership does not conflict
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - establishes the Chroma-backed document embedding workflow
- **User Story 2 (P2)**: Depends on User Story 1’s shared embedding store and API shape, but remains independently testable once that base exists
- **User Story 3 (P3)**: Depends on User Story 1’s Chroma validation path and can extend it with explicit failure handling

### Within Each User Story

- Tests MUST be written and FAIL before implementation for executable changes
- Shared data and API contracts before feature behavior
- Core fit-path implementation before prompting/visualization integration
- Documentation/example updates before the story is closed
- Story complete before moving to the next dependent story

### Parallel Opportunities

- T002 and T003 can run in parallel during setup
- T005 and T006 can run in parallel during foundational work
- T010 and T011 can run in parallel for User Story 1
- T019 and T020 can run in parallel for User Story 2
- T026 and T027 can run in parallel for User Story 3
- Documentation tasks within a story can often run in parallel with late-stage code stabilization

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Add constructor and fit-path regression tests for embedding_source=\"chromadb\" in test/TestTopicGPT_init_and_fit.py"
Task: "Add package-level Chroma-backed fit regression coverage in test/TestPackage/TestTopicGPT_init_and_fit.py"

# Launch parallel foundational implementation for User Story 1:
Task: "Implement the ChromaDB retrieval adapter in src/topicgpt/ChromaEmbeddingSource.py"
Task: "Implement the disk-backed document embedding store in src/topicgpt/EmbeddingStore.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Verify Chroma-backed full-corpus fit works without whole-matrix RAM residency
5. Demo the Chroma-backed fit workflow

### Incremental Delivery

1. Complete Setup + Foundational → shared document embedding infrastructure ready
2. Add User Story 1 → validate Chroma-backed fit and topic extraction
3. Add User Story 2 → validate reuse, prompting, visualization, and vocab-regression behavior
4. Add User Story 3 → validate early failures and troubleshooting paths
5. Finish polish tasks and full regression verification

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 fit-path integration
   - Developer B: User Story 2 prompting/visualization compatibility
   - Developer C: User Story 3 validation failures and docs
3. Merge on shared API boundaries defined in the foundational phase

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing executable changes
- Keep the ChromaDB scope limited to document embeddings
- Preserve the existing OpenAI/in-memory vocabulary embedding workflow throughout implementation
