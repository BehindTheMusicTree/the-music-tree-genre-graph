---
name: code-review
description: Repository-specific context for reviewing pull requests in the-music-tree-core. Use this whenever reviewing changes to the packages/genre-graph distribution (the pure semantic genre graph, its schema, validation and tests) or the packages/geohistory distribution (geographic evidence and processing).
license: MIT
---

`the-music-tree-core` hosts pure Python domain libraries. It ships two pure Python distributions: `the-music-tree-genre-graph` in `packages/genre-graph` (jsonschema as the sole runtime dependency) and `the-music-tree-geohistory` in `packages/geohistory` (no base dependency; Polars and Shapely in the `processing` extra). The Django kit that used to live here was absorbed by `grow-the-music-tree-api`; do not reintroduce Django models, serializers, migrations or settings into this repository.

## Scope boundary

Flag any PR that:
- Adds Django, DRF or database code under `packages/`. Persistence, transactions and presentation trees belong to consuming services (Grow API).
- Makes `the_music_tree_genre_graph` import anything outside the standard library and `jsonschema`.
- Makes the base import of `the_music_tree_geohistory` require Django, Polars, NumPy or Shapely.
- Treats geographic relations as musical membership, fills unknown dates, drops entity IDs, provenance or ranks, or infers containment from overlap or succession.
- Adds ingestion, credentials, scheduling, artifact paths or source data to geohistory: they belong to pipelines.
- Changes the `the_music_tree_genre_graph` public API or the graph schema without a version bump and a consumer note (pipelines and Grow vendor copies).
- Edits a package's `pyproject.toml` version or `CHANGELOG.md` by hand: release-please owns them.

## Contracts

- `genre_graph.schema.json` in the package is the graph contract; its `$id` is an identifier and must not change silently.
- Graph releases are tagged `graph-v<version>` and published to PyPI through `.github/genre-graph-release-policy.json`. Historical tags stay as they are.
- Geohistory releases are tagged `geohistory-v<version>` and published to PyPI through `.github/geohistory-release-policy.json`.

## Tests and fixtures

- Tests live in `packages/genre-graph/tests/`. The fixtures under `tests/fixtures/genre_graph/` are frozen data: `observed-additional-children.json` is checksum-tested and excluded from `end-of-file-fixer`; do not edit it.
- `scripts/check-graph-distributions.sh` replays the graph tests against the built wheel and sdist in an isolated environment. A change to those tests or fixtures must keep that script working.
- Geohistory tests live in `packages/geohistory/tests/`; `scripts/check-geohistory-distributions.sh` runs them against the built wheel, with and without the `processing` extra.

## Style and tooling

- Ruff config is vendored from `hear-the-music-tree-api/baselines/ruff.toml` (`line-length = 120`) via `extend` in the root `pyproject.toml`; do not suggest a different line length or a local divergence.
- `mypy` checks `packages/genre-graph/src` with the root configuration, and geohistory (`src`, `scripts`, `tests`) with its own, stricter one.
- Geohistory keeps its own Ruff configuration in `packages/geohistory/pyproject.toml`.
- No `print()` or debug leftovers in the package.
- Root tooling is a uv virtual workspace: a root `[project]` table or a new published package is a regression unless the PR says so.
