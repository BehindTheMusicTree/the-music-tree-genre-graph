#!/usr/bin/env bash
# Exercise the built wheel in temporary consumers, outside the uv workspace.
set -euo pipefail

geography_python="${1:?Usage: check-geography-distributions.sh PYTHON_VERSION}"
repo_root="$(cd "$(dirname "$0")/.." && pwd)"
consumer_dir="$(mktemp -d)"
trap 'rm -rf "$consumer_dir"' EXIT

package_dir="$repo_root/packages/geography"
cp "$package_dir/scripts/check_contract_install.py" "$consumer_dir/"
cp -R "$package_dir/tests" "$consumer_dir/tests"
wheels=("$repo_root"/dist/geography/the_music_tree_geography-*.whl)
cd "$consumer_dir"
printf "[pytest]\n" > pytest.ini

uv venv --python "$geography_python" base
uv pip install --python base/bin/python "${wheels[@]}"
base/bin/python -I check_contract_install.py

uv venv --python "$geography_python" processing
uv pip install --python processing/bin/python "${wheels[0]}[processing]" pytest==9.1.1
processing/bin/python -I -m pytest tests --import-mode=importlib --rootdir=. -c pytest.ini -p no:cacheprovider -q
