# Feature Specification: Vector Database Embedding Support

**Feature Branch**: `001-vector-db-embeddings`  
**Created**: 2026-04-16  
**Status**: Draft  
**Input**: User description: "The current implementation requires that all computed embeddings be loaded into memory at the same time (see TopicGPT.py::254); This makes this framework impractional for large datasets that cannot be held in RAM. As an user, I want to be able to load pre computed embeddings from a local vector database instead of a .pickle file, and I want my analysis to consider all vectors, even if they can't all be held in memory at the same time."

## Clarifications

### Session 2026-04-16

- Q: For this feature, should vocab embeddings remain on the current OpenAI/in-memory workflow, or should they also be moved into the new large-dataset storage design? → A: Keep vocab embeddings on the current OpenAI/in-memory workflow for this feature.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Analyze Large Corpora From Local Storage (Priority: P1)

As a TopicGPT user working with a corpus whose document embeddings do not fit in
memory at once, I want to run topic analysis directly from a local vector
database so I can include the full dataset without converting embeddings into a
single in-memory array.

**Why this priority**: This is the core value of the feature. Without it, large
corpora remain impractical to analyze in TopicGPT.

**Independent Test**: Configure a corpus whose embeddings are stored in a local
vector database and whose full embedding set cannot be loaded into memory at
once. Start an analysis run and verify that the run completes using all mapped
documents and produces topics without requiring the user to split the dataset
manually.

**Acceptance Scenarios**:

1. **Given** a corpus and a matching local vector database containing
   precomputed embeddings for all corpus documents, **When** the user starts a
   TopicGPT analysis using that vector source, **Then** the analysis uses the
   stored embeddings as the document-embedding input without requiring a pickle
   export.
2. **Given** a corpus whose total embedding set exceeds available working
   memory, **When** the user runs analysis from the local vector database,
   **Then** TopicGPT considers the full set of mapped embeddings and completes
   without requiring all embeddings to reside in memory simultaneously.

---

### User Story 2 - Reuse External Embeddings Reliably (Priority: P2)

As a user who already maintains embeddings in local storage, I want TopicGPT to
validate and reuse those embeddings consistently so I can repeat analyses
without re-embedding the corpus or manually rebuilding a pickle artifact.

**Why this priority**: Reuse is the main operational benefit of adopting a
local vector store instead of a one-off serialized file.

**Independent Test**: Point two successive TopicGPT runs at the same local
vector database and verify that both runs can reuse the stored embeddings and
surface the same corpus coverage validation rules.

**Acceptance Scenarios**:

1. **Given** a local vector database with stored embeddings for a corpus,
   **When** the user reruns the same analysis configuration, **Then** TopicGPT
   reuses the stored embeddings without requiring recomputation or conversion to
   another file format.
2. **Given** a local vector database whose records no longer match the selected
   corpus, **When** the user starts analysis, **Then** TopicGPT reports the
   mismatch before producing final topics.

---

### User Story 3 - Detect Storage and Coverage Problems Early (Priority: P3)

As a user running large analyses, I want clear validation feedback when the
local vector database is incomplete or inconsistent so I can correct data
problems before trusting the resulting topics.

**Why this priority**: Large-dataset workflows are difficult to debug after a
long run has already started, so early feedback prevents wasted time and
misleading outputs.

**Independent Test**: Attempt an analysis where the local vector database has
missing, duplicate, unreadable, or dimensionally inconsistent embeddings and
verify that TopicGPT stops with a clear explanation of the specific issue.

**Acceptance Scenarios**:

1. **Given** a local vector database missing embeddings for some corpus
   documents, **When** the user starts analysis, **Then** TopicGPT identifies
   the missing coverage and explains that the analysis cannot proceed with
   silent omissions.
2. **Given** embeddings in the local vector database with incompatible shape or
   invalid values, **When** the user starts analysis, **Then** TopicGPT reports
   the validation failure and does not return partial final results disguised as
   a successful run.

### Edge Cases

- The local vector database contains fewer embeddings than corpus documents.
- The local vector database contains extra records that are not part of the
  selected corpus.
- Embeddings exist for all documents but are returned in a different order than
  the input corpus.
- Some stored embeddings have a different dimensionality from the rest.
- The local vector database becomes unavailable during a long-running analysis.
- A user chooses the new local vector database workflow for document embeddings
  while continuing to rely on the existing vocabulary-embedding workflow.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: TopicGPT MUST allow users to provide a local vector database as a
  source of precomputed document embeddings for analysis.
- **FR-002**: TopicGPT MUST continue to support the existing document-embedding
  workflows that use computed embeddings or pickle-based reuse.
- **FR-003**: TopicGPT MUST let users run topic analysis using all embeddings
  mapped to the selected corpus without requiring the full embedding set to be
  loaded into memory simultaneously.
- **FR-004**: TopicGPT MUST validate corpus-to-embedding coverage before final
  analysis results are returned and MUST surface missing, duplicate, unreadable,
  or dimensionally inconsistent embedding records.
- **FR-005**: TopicGPT MUST preserve document-to-embedding identity throughout
  the analysis so that all topics and topic-level document references reflect
  the full selected corpus rather than an implicit subset.
- **FR-006**: TopicGPT MUST provide a user-visible way to select the local
  vector database workflow instead of the pickle-based workflow for document
  embeddings.
- **FR-007**: TopicGPT MUST allow repeated analyses to reuse embeddings already
  stored in the local vector database without requiring a new export step.
- **FR-008**: TopicGPT MUST report when an analysis cannot continue because the
  local vector database is unavailable or returns invalid data during the run.
- **FR-009**: TopicGPT MUST keep existing topic-analysis outputs available to
  users after a successful run, including topic extraction and topic inspection
  based on the full analyzed corpus.
- **FR-010**: TopicGPT MUST limit the ChromaDB-backed storage workflow in this
  feature to document embeddings; vocabulary embeddings remain on the existing
  OpenAI/in-memory path.

### Compatibility & Integration Requirements *(mandatory)*

- The specification affects the public TopicGPT workflow for supplying document
  embeddings, including constructor-time configuration, analysis startup, and
  any user-visible persistence/reuse entry points that currently mention pickle
  files.
- The change is intended to be backward compatible: existing pickle-based and
  computed-embedding workflows remain supported, while the local vector database
  path is added as an alternative source.
- Provider-specific authentication and configuration for LLM calls remain
  separate from the new document-embedding source selection so users can reuse
  local embeddings without changing provider setup expectations.
- Vocabulary embeddings remain on the existing OpenAI-based computation and
  in-memory usage path for this feature; only document embeddings move to the
  local vector-database storage workflow.
- For the same corpus, same stored embeddings, and same analysis settings, the
  feature MUST produce equivalent corpus coverage and stable analysis behavior
  regardless of how embeddings are partitioned during processing, within the
  existing nondeterministic bounds of the analysis pipeline.

### Key Entities *(include if feature involves data)*

- **Embedding Source**: A user-selected location that supplies precomputed
  document embeddings for a corpus, including pickle files and local vector
  databases.
- **Embedding Record**: The stored vector and identifier needed to match one
  corpus document to one document embedding.
- **Corpus Coverage Report**: The validation result that confirms whether every
  required corpus document has one usable embedding and highlights missing,
  duplicate, or invalid records.
- **Analysis Run**: A single topic-analysis attempt over a selected corpus and
  embedding source, including validation, topic extraction, and resulting topic
  outputs.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can start a TopicGPT analysis from a local vector database
  without first exporting embeddings to a pickle file.
- **SC-002**: A qualifying large-corpus analysis processes 100% of the
  documents with stored embeddings referenced by the selected corpus without the
  user manually partitioning the corpus into multiple runs.
- **SC-003**: When the local vector database is incomplete or invalid, users
  receive a clear failure message before final topics are presented.
- **SC-004**: Existing users who continue using computed embeddings or
  pickle-based reuse can complete their current workflows without behavior
  regressions attributable to this feature.

## Assumptions

- Users can identify or derive a stable mapping between each corpus document and
  its stored embedding record.
- The initial scope covers document embeddings stored in a local vector
  database; vocabulary embeddings remain on the existing OpenAI/in-memory workflow
  unless the user supplies a compatible alternative through already supported
  inputs.
- The local vector database is reachable from the machine running TopicGPT and
  can return embeddings for the selected corpus during the analysis window.
- Users expect large-run validation to fail fast on missing or invalid
  embeddings rather than silently excluding affected documents.

## Documentation & Example Impact *(mandatory)*

- **README.md**: Update setup and usage guidance to explain the new local vector
  database workflow for precomputed document embeddings and when to use it
  instead of pickle reuse.
- **docs/**: Update reference and quickstart documentation to describe required
  corpus-to-embedding mapping, validation behavior, and large-dataset analysis
  expectations.
- **examples/**: Add or update an example workflow that demonstrates reusing
  precomputed embeddings from local vector storage for a large-corpus analysis.
