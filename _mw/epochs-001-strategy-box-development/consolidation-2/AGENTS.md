# Knowledge consolidation priorities

**Science → WHAT → HOW → About → Architecture → LLD**

Develop and review each layer across all six subjects before expanding the next.
This order takes precedence over the per-subject sequence in `PROGRAM.md` §4.

WHAT defines the intended capabilities, outcomes and limits of Strategy Box.
Every target HOW article must identify the WHAT requirements it explains
and show how the system fulfills them. Draw on Science, research and existing
implementations. Resolve missing or conflicting requirements in WHAT first.

Design the WHAT and HOW directory trees independently within each subject.
Group WHAT by user goals, domain concepts and capabilities. Group HOW by
workflows and technical mechanisms. Base placement on these relationships
regardless of when a topic was researched or written.

After reviewing HOW and before starting Architecture, design the structure
of About and write it from WHAT and HOW around readers' goals and first steps.

Cross-layer checks, revisions and clearly labeled guides to current behavior
can continue throughout.

## Target repository architecture

Architecture must establish both the logical product architecture and
the complete physical architecture of the target repositories.

Publish the target repository architecture under `docs/04-Architecture/`
in one or more coordinated Markdown documents with a single entry point.

Design the complete repository and directory structure, package and
module boundaries, architecturally significant files, entry points,
contracts, resources, configuration, tests and dependency directions.
Identify concrete target paths, responsibilities and relationships to
the logical architecture. Define reusable structural patterns and their
applicability where appropriate.

Resolve repository ownership, shared and independent package layouts,
extraction boundaries and supported deployment variants. Evaluate the
existing source organisation critically and design the target structure
from engineering and functional requirements.

Every LLD mechanism must explicitly identify its realizing elements in
the target repository architecture, separately from its dependencies.
Preserve stable references and support navigation in both directions.

Verify completeness and consistency across the logical architecture,
physical repository structure and LLD. Resolve missing or conflicting
allocations at the Architecture level before accepting dependent LLD.

Apply this requirement retrospectively to existing Architecture and LLD
contributions. Complete and review the repository architecture before
further substantial LLD expansion.

Keep this work within architectural and low-level design. No source
construction, repository creation, code relocation or CLD generation
is authorized.
