# Publishing the pure genre graph

This repository publishes two packages. This page covers `the-music-tree-genre-graph` (`packages/genre-graph`);
`the-music-tree-geohistory` follows the same chain with its own policy, changelog, `geohistory-vX.Y.Z` tags and
`tag-geohistory`, `build-geohistory` and `publish-geohistory` jobs. The graph is
released by release-please from `main` (`release-please-config.json`, `.release-please-manifest.json`) with
`.github/genre-graph-release-policy.json`, its own changelog (`packages/genre-graph/CHANGELOG.md`) and
`graph-vX.Y.Z` tags. Every job of `.github/workflows/release.yml` pins the same github-workflows commit.
The former Django kit is no longer released from here (it was absorbed by `grow-the-music-tree-api`).

## Setup

Configure the PyPI Trusted Publisher for `the-music-tree-genre-graph` with owner
`BehindTheMusicTree`, repository `the-music-tree-core`, workflow filename
`release.yml`, and environment `pypi`. This external setup is not verified by local
checks. No API token is used. Changes to repository environment settings go through
`github-config` under the organization's existing policy.

## Release sequence

1. Merge Conventional-Commit PRs into `main`; release-please keeps one release PR up to date with
   the package version, `uv.lock` and its changelog. Only changes under `packages/genre-graph` bump the graph.
2. CI arms auto-merge on the release PR; merging it (once the required checks pass) triggers `release.yml`, which runs in order:
   `tag-graph` (tags `graph-vX.Y.Z` when the graph version is not tagged yet), `build-graph`,
   `publish-graph` (Trusted Publishing, then PyPI filename/hash verification) and `release-please`.
3. A push without a graph release skips the graph jobs; `release-please` still runs to keep the release PR current.

The release PR is auto-merged by CI (`auto-merge: true` on the `release-please` job), so merging it is
the publication step and there is no human approval beyond the required checks. To hold a release,
disable auto-merge on the PR or close it. Never create or move tags manually.

## Recovering a partial publication

Use "Re-run failed jobs" on the `Release` run to retain the original build artifact. The pinned
helper verifies its manifest and compares remote PyPI filenames and SHA-256 hashes.
It uploads only missing files, then verifies the complete file set. A mismatch fails
and requires investigation. Do not move a tag or enable blind `skip-existing`.
Rebuilding may produce different bytes; investigate such differences before retrying.
