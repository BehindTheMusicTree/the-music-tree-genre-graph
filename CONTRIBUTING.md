# Contributing Guidelines

Thank you for your interest in contributing! This project is currently maintained by a solo developer, but contributions, suggestions, and improvements are welcome.

## Table of Contents

- [Contributors vs Maintainers](#contributors-vs-maintainers)
- [Development Workflow](#development-workflow)
  - [1. Environment Setup](#1-environment-setup)
  - [2. Branching](#2-branching)
  - [3. Testing](#3-testing)
  - [4. Committing](#4-committing)
  - [5. Pull Request Process](#5-pull-request-process)
  - [6. Releasing (For Maintainers)](#6-releasing-for-maintainers)
- [License & Attribution](#license--attribution)

## Contributors vs Maintainers

**Contributors** can submit bug reports and feature requests via GitHub Issues, propose changes via Pull Requests, improve documentation, and participate in discussions.

**Maintainers** review and merge Pull Requests, manage repository configuration, and are responsible for project direction.

**Important:** No direct commits to `main` — all changes, including from maintainers, go through Pull Requests.

Currently this project has a solo maintainer, but the role may expand as the project grows.

## Development Workflow

### 1. Environment Setup

#### Prerequisites

- Python 3.14 (the packages support 3.12+)
- [uv](https://docs.astral.sh/uv/)

#### Installation

```bash
git clone https://github.com/BehindTheMusicTree/the-music-tree-core.git
cd the-music-tree-core
uv sync
```

This repository is a uv workspace: the root holds tooling, and the publishable packages are
`packages/genre-graph` (`the-music-tree-genre-graph`) and `packages/geohistory` (`the-music-tree-geohistory`). The former Django kit is maintained in `grow-the-music-tree-api`.

### 2. Branching

This project follows [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow).

- **`main`** — the only long-lived branch, the default branch and PR target. No direct commits —
  only merged PRs. Every merge to `main` is validated by CI.
- **Topic branches** (`feature/<name>`, `fix/<name>`, `chore/<name>`, `ci/<name>`, …) — branched from
  `main`, merged back into `main` via PR with a Conventional-Commits title.
- **`release-please--*`** — the release PR, opened and kept up to date automatically (see Releasing).

There is no automated branch-name enforcement — these prefixes are a convention, not a CI-checked rule.

### 3. Testing

```bash
uv run pytest
```

Tests live in each package's `tests` directory. CI runs the same checks through `scripts/check.sh`. Also run these before opening a PR:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv build --package the-music-tree-genre-graph --out-dir dist/genre-graph
bash scripts/check-graph-distributions.sh 3.12   # or 3.14
uv build --package the-music-tree-geohistory --out-dir dist/geohistory
bash scripts/check-geohistory-distributions.sh 3.12   # or 3.14
```

### 4. Committing

Structured commit format inspired by [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/):

```
<type>(<scope>): <summary>
```

Types: `feat`, `fix`, `refactor`, `docs`, `chore`, `test`, `style`, `perf`, `ci`.

Examples:

- `feat(genre-graph): accept regional ancestry in selections`
- `fix(genre-graph): reject duplicate node identities`
- `chore: update dependencies`

Use imperative mood, keep the summary under ~70 characters, include issue IDs when applicable.

### 5. Pull Request Process

Before opening a PR:

- ✅ `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`, and `uv run pytest` pass
- ✅ New behaviour has corresponding tests in the package's `tests` directory
- ✅ The PR title is a valid Conventional Commit (it drives the release notes; do not edit `CHANGELOG.md` by hand)
- ✅ `README.md` and `docs/` updated if the package's scope or usage changed
- ✅ No secrets, large files, or accidental commits
- ✅ Branch targets `main`

**PR title** follows the same `<type>(<scope>): <summary>` format as commits.

### 6. Releasing (For Maintainers)

Releases are automated with [release-please](https://github.com/googleapis/release-please) on `main`:

1. Merging Conventional-Commit PRs that touch a package under `packages/` makes the `Release` workflow open or update
   a single release PR. It bumps the `pyproject.toml` (and `uv.lock`) and writes the `CHANGELOG.md` of each
   package that changed.
2. CI arms squash auto-merge on the release PR, so it merges once the required checks pass, with no
   human review (to hold a release, disable auto-merge on the PR or close it). The `Release` workflow then tags
   `graph-v<version>` or `geohistory-v<version>`, builds the distributions, and publishes them to PyPI (Trusted Publishing, environment `pypi`).
3. A failed job is recovered with "Re-run failed jobs"; already published files are not re-uploaded.
4. Consumers (`grow-the-music-tree-api`) re-pin their dependency on the released package to the new version.

Do not create or push tags locally.

## License & Attribution

All contributions are made under the project's Apache License 2.0. You retain authorship of your code; the project retains redistribution rights under the same license. See the [LICENSE](LICENSE) file for details.
