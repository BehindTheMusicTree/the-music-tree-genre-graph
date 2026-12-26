# Project agent guidance

## What this is

Pure Python domain libraries used by both the pipelines and Grow (repository `the-music-tree-core`, formerly
`the-music-tree-genre-graph`). It ships two pure Python distributions, with no Django and no database:
`the-music-tree-genre-graph` in `packages/genre-graph` (jsonschema only) and `the-music-tree-geohistory` in
`packages/geohistory` (no base dependency; Polars and Shapely in the `processing` extra). The Django genre/tag/criteria kit
that used to live here was absorbed by `grow-the-music-tree-api` (#876); do not add Django code back.
Not a deployable service.

The root is a uv virtual workspace holding tooling only (no root `[project]`). Each package keeps its PyPI name,
import path and tag prefix (`graph-v`, `geohistory-v`).

## Commands

```bash
uv sync                       # install (dev group)
uv run pytest                 # tests of every package
uv run ruff check .
uv run ruff format --check .
uv run mypy                   # packages/genre-graph/src
uv run --directory packages/geohistory python -m mypy   # stricter, its own configuration
scripts/check.sh              # lint + tests, the entry point CI runs
uv build --package the-music-tree-genre-graph --out-dir dist/genre-graph
bash scripts/check-graph-distributions.sh 3.12   # or 3.14
uv build --package the-music-tree-geohistory --out-dir dist/geohistory
bash scripts/check-geohistory-distributions.sh 3.12   # or 3.14
```

Ruff config extends `baselines/ruff.toml` (vendored from `hear-the-music-tree-api`).

## Architecture

- `packages/genre-graph/src/the_music_tree_genre_graph/`: `GenreGraph`, validation, global roots, selections,
  and the bundled `genre_graph.schema.json`. Read `docs/genre-graph-v2.md` for the contract.
- `packages/genre-graph/tests/fixtures/genre_graph/` holds frozen fixtures. `observed-additional-children.json`
  is checksum-tested: do not edit it.
- `packages/geohistory/src/the_music_tree_geohistory/`: geographic evidence records and spatial/time processing.
  Read `packages/geohistory/README.md` for ownership and compatibility rules.

## Geohistory rules

- The base package must import without Django, Polars, NumPy or Shapely; only the `processing` extra may depend on them.
- Geographic relations are evidence, not musical membership: keep unknown dates null, preserve entity IDs,
  provenance and ranks, never infer containment from overlap or succession.
- Ingestion, credentials, scheduling and artifact paths belong to pipelines; do not add them here. Source data is
  not redistributed.

## Contributing conventions (see CONTRIBUTING.md for full detail)

- GitHub Flow. No direct commits to `main` — everything goes through a PR. Topic branches
  (`feature/`, `fix/`, `chore/`, `ci/`) are cut from `main` and merged back into `main`.
- Commit/PR title format: `<type>(<scope>): <summary>` (Conventional-Commits-inspired; types:
  `feat`, `fix`, `refactor`, `docs`, `chore`, `test`, `style`, `perf`, `ci`).
- Do not edit `CHANGELOG.md` or versions by hand: release-please builds them from Conventional-Commit
  PR titles. Update `README.md` if the package's scope or usage changes.
- Releases come from the release-please PR on `main` (`.github/workflows/release.yml`), which CI
  auto-merges once the required checks pass. Releases are tagged `graph-v<version>` or `geohistory-v<version>`, then built and published to PyPI.
