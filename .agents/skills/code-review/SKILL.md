---
name: code-review
description: Repository-specific context for reviewing pull requests in the-music-tree-genre-kit. Use this whenever reviewing changes to the packages/genre-graph distribution (the pure semantic genre graph, its schema, validation and tests).
license: MIT
---

`the-music-tree-genre-kit` is now a graph-only repository. Its only shipped artifact is the pure Python distribution `the-music-tree-genre-graph` in `packages/genre-graph` (jsonschema as the sole runtime dependency, no Django). The Django kit that used to live here was absorbed by `grow-the-music-tree-api`; do not reintroduce Django models, serializers, migrations or settings into this repository.

## Scope boundary

Flag any PR that:
- Adds Django, DRF or database code under `src/` or `packages/genre-graph/`. Persistence, transactions and presentation trees belong to consuming services (Grow API).
- Makes `the_music_tree_genre_graph` import anything outside the standard library and `jsonschema`.
- Changes the `the_music_tree_genre_graph` public API or the graph schema without a version bump and a consumer note (pipelines and Grow vendor copies).
- Edits `packages/genre-graph/pyproject.toml` version or `CHANGELOG.md` by hand: release-please owns them.

## Contracts

- `src/the_music_tree_genre_kit/schemas/genre_tree.schema.json` is the Gold genre-tree contract, pinned by path and by tag by consumers that vendor it. Changes ship in a release before any consumer updates its copy.
- `genre_graph.schema.json` in the package is the graph contract; its `$id` is an identifier and must not change silently.
- Graph releases are tagged `graph-v<version>` and published to PyPI through `.github/genre-graph-release-policy.json`. Historical tags stay as they are.

## Tests and fixtures

- Tests live in `packages/genre-graph/tests/`. The fixtures under `tests/fixtures/genre_graph/` are frozen data: `observed-additional-children.json` is checksum-tested and excluded from `end-of-file-fixer`; do not edit it.
- `scripts/check-graph-distributions.sh` replays the graph tests against the built wheel and sdist in an isolated environment. A change to those tests or fixtures must keep that script working.

## Style and tooling

- Ruff config is vendored from `hear-the-music-tree-api/baselines/ruff.toml` (`line-length = 120`) via `extend` in the root `pyproject.toml`; do not suggest a different line length or a local divergence.
- `mypy` checks `packages/genre-graph/src` only.
- No `print()` or debug leftovers in the package.
- Root tooling is a uv virtual workspace: a root `[project]` table or a second published package is a regression unless the PR says so.
