# the-music-tree-core

[![Test](https://github.com/BehindTheMusicTree/the-music-tree-core/actions/workflows/ci.yml/badge.svg)](https://github.com/BehindTheMusicTree/the-music-tree-core/actions/workflows/ci.yml)

Pure Python domain libraries used by both the data pipelines and
[`grow-the-music-tree-api`](https://github.com/BehindTheMusicTree/grow-the-music-tree-api). Django code, source data and
pipeline orchestration do not belong here.

It ships two packages, each with its own version and PyPI release:

- `the-music-tree-genre-graph`, in [`packages/genre-graph`](packages/genre-graph);
- `the-music-tree-geohistory`, in [`packages/geohistory`](packages/geohistory): geographic evidence, historical scope
  and reference land processing. See its [README](packages/geohistory/README.md).

The Django genre/tag/criteria kit that used to live here is now in `grow-the-music-tree-api`.

## Genre graph

The [semantic graph v2 contract](docs/genre-graph-v2.md) provides a strict schema and in-memory
`GenreGraph` validation, global-root evaluation, node merging, scoped expression selections,
attribution normalization and regional ancestry.

The package is pure Python (3.12+, jsonschema only, no Django or database). Import `GenreGraph`,
`GraphValidationError` and `load_genre_graph_schema` from `the_music_tree_genre_graph`. It is released
independently on PyPI with `graph-v<version>` tags.

Reproduce the distribution checks with:

```bash
uv build --package the-music-tree-genre-graph --out-dir dist/genre-graph
bash scripts/check-graph-distributions.sh 3.12   # or 3.14
```

## Geohistory

The base package depends on nothing; reference land processing, Wikidata statement classification and time-span
transforms need the `processing` extra (Polars, Shapely). It is released with `geohistory-v<version>` tags.

```bash
uv build --package the-music-tree-geohistory --out-dir dist/geohistory
bash scripts/check-geohistory-distributions.sh 3.12   # or 3.14
```

## Gold genre-tree schema

The JSON Schema of the Gold genre-tree export is owned by `grow-the-music-tree-api` (`packages/genre-kit`). Releases up to `v0.84.1` still carry the copy at `src/the_music_tree_genre_kit/schemas/genre_tree.schema.json` for pinned consumers.

## Development

The root is a uv virtual workspace (tooling only, no published root package). Validate with `scripts/check.sh`.
Tests live in each package's `tests` directory, and the frozen fixtures in `packages/genre-graph/tests/fixtures`.
