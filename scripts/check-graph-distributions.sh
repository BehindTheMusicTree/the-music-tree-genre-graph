#!/usr/bin/env bash
# Exercise built artifacts in a temporary consumer, outside the uv workspace.
set -euo pipefail

graph_python="${1:?Usage: check-graph-distributions.sh PYTHON_VERSION}"
repo_root="$(cd "$(dirname "$0")/.." && pwd)"
consumer_dir="$(mktemp -d)"
trap 'rm -rf "$consumer_dir"' EXIT

tests_dir="$repo_root/packages/genre-graph/tests"
cp "$tests_dir"/test_genre_graph.py "$tests_dir"/test_genre_graph_observations.py "$consumer_dir/"
mkdir -p "$consumer_dir/fixtures"
cp -R "$tests_dir/fixtures/genre_graph" "$consumer_dir/fixtures/"
cd "$consumer_dir"
printf "[pytest]\n" > pytest.ini
for graph_artifact in "$repo_root"/dist/genre-graph/the_music_tree_genre_graph-*.{whl,tar.gz}; do
  uv venv --python "$graph_python" .venv
  uv pip install --python .venv/bin/python "$graph_artifact" pytest==8.1.1
  .venv/bin/python -I -c '
import importlib.util
import sys
from pathlib import Path
import the_music_tree_genre_graph as graph

if importlib.util.find_spec("django") is not None:
    raise RuntimeError("Pure distribution unexpectedly requires Django")
if not Path(graph.__file__).is_relative_to(sys.prefix):
    raise RuntimeError("Graph was imported outside the isolated environment")
graph.load_genre_graph_schema()
'
  .venv/bin/python -I -m pytest --rootdir=. -c pytest.ini -p no:cacheprovider \
    test_genre_graph.py test_genre_graph_observations.py
  rm -rf .venv
done
