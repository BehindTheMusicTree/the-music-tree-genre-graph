# Project agent guidance

## What this is

A graph-only repository. Its shipped artifact is `packages/genre-graph`, the pure Python distribution
`the-music-tree-genre-graph` (jsonschema only, no Django, no database). The Django genre/tag/criteria kit
that used to live here was absorbed by `grow-the-music-tree-api` (#876); do not add Django code back.
Not a deployable service.

The root is a uv virtual workspace holding tooling only (no root `[project]`). The graph package
keeps its PyPI name, `the_music_tree_genre_graph` import path, `graph-v` tags and publisher.

## Commands

```bash
uv sync                       # install (dev group)
uv run pytest                 # tests in packages/genre-graph/tests
uv run ruff check .
uv run ruff format --check .
uv run mypy                   # packages/genre-graph/src
scripts/check.sh              # lint + tests, the entry point CI runs
uv build --package the-music-tree-genre-graph --out-dir dist/genre-graph
bash scripts/check-graph-distributions.sh 3.12   # or 3.14
```

Ruff config extends `baselines/ruff.toml` (vendored from `hear-the-music-tree-api`).

## Architecture

- `packages/genre-graph/src/the_music_tree_genre_graph/`: `GenreGraph`, validation, global roots, selections,
  and the bundled `genre_graph.schema.json`. Read `docs/genre-graph-v2.md` for the contract.
- `src/the_music_tree_genre_kit/schemas/genre_tree.schema.json`: the Gold genre-tree export schema, kept at
  its path because pipelines vendor it by path and tag. No code here loads it.
- `packages/genre-graph/tests/fixtures/genre_graph/` holds frozen fixtures. `observed-additional-children.json`
  is checksum-tested: do not edit it.

## Contributing conventions (see CONTRIBUTING.md for full detail)

- GitHub Flow. No direct commits to `main` — everything goes through a PR. Topic branches
  (`feature/`, `fix/`, `chore/`, `ci/`) are cut from `main` and merged back into `main`.
- Commit/PR title format: `<type>(<scope>): <summary>` (Conventional-Commits-inspired; types:
  `feat`, `fix`, `refactor`, `docs`, `chore`, `test`, `style`, `perf`, `ci`).
- Do not edit `CHANGELOG.md` or versions by hand: release-please builds them from Conventional-Commit
  PR titles. Update `README.md` if the package's scope or usage changes.
- Releases come from the release-please PR on `main` (`.github/workflows/release.yml`), which CI
  auto-merges once the required checks pass. Graph releases are tagged `graph-v<version>`, then built and published to PyPI.
