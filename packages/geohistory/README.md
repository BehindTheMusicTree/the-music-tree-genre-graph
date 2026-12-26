# TheMusicTree geohistory

Geographic evidence and spatial processing extracted from the Apache-2.0
`BehindTheMusicTree/the-music-tree-pipelines` geohistory pipeline.

This supports cultural and historical geography: cultural areas can overlap and
change over time, and their memberships need not match administrative or
statistical regions. Spatial containment is a separate relation from cultural
affiliation. Callers supply explicit curated affiliations; the processing layer
does not derive them from polygons or impose a single regional partition.

The base package exposes immutable records and pure place-anchoring and overview-planning
functions without Django, Polars, NumPy or Shapely. Install the `processing` extra for
reference land processing, Wikidata statement classification and historical
time-span/succession transforms.

Geographic relationships are evidence, not musical membership. Unknown periods
remain unknown; conflicting evidence remains explicit. Succession, display
geometry and overlap alone do not prove containment. Entity IDs, provenance,
statement ranks and existing processing results are preserved.

Pipelines retains ingestion, credentials, scheduling, artifact paths, curated
inputs and musical interpretation. Generated datasets stay outside this repo.

## Ownership and compatibility

The processing modules preserve the geohistory algorithms, source names, ranks,
entity IDs and temporal precision from pipelines commit
`d382634`. Pipelines owns Bronze schemas, loading curated overrides, orchestration,
Parquet paths and musical interpretation. Callers pass frames and overrides into
`entity_time_span.resolve_time_spans` and `entity_succession.resolve_succession`;
these functions return frames without reading or writing artifacts. Unknown dates
stay null, and succession edges remain evidence rather than musical membership.

`resolve_time_spans` takes three further keyword-only frames: `neighbour_claims`
(date claims of replaced/replacing items outside the entity set),
`instance_qualifiers` (`P582` qualifying `P31`) and `cliopatria`
(`wikidata_id, from_year, to_year`, a null `to_year` meaning ongoing). Per side,
the lowest priority wins: `P571`/`P576` (1), `P580`/`P582` (2), `period` (3),
`glottolog` (4), `instance_qualifier` (5, end only), `succession` (6: start from
the end of a `P1365` predecessor, end from the start of a `P1366` successor, using
only the neighbour's own priority 1-2 dates; `neighbour_claims` is merged with
`claims`), `cliopatria` (7, no precision, polities only); curated overrides always win. An override frame carries `entity_id`, `start_year`,
`end_year` and the booleans `is_open_start` and `is_open_ended`. `is_open_start: true` leaves the entity without a
start (`start_year`, `start_precision` and `start_source` null whatever the sources say) and raises together with a
`start_year`. `is_open_ended: true` leaves the entity without an end (`end_year`, `end_precision` and `end_source` null
whatever the sources say) and raises together with an `end_year`. `current_entity_ids` (required keyword) lists entities that still
exist: for them the inferred ends (priority 5-7) are dropped, so only their own
`P576`/`P582` or a curated override can end them; start dates are unaffected. `polity_entity_ids` (required keyword, `frozenset[str]`) lists the
polity entities: only they take a `cliopatria` date, since a Cliopatria QID often names a
people, region or city rather than the polity.
A span whose best start falls after its best end drops the bound of weaker
priority (both on equal priority) and takes that side's next candidate, so an end
inferred from a successor founded earlier never closes an entity before it starts.
A curated year removes the resolved candidates of the other side that it rules out (a start after a curated end, an end before a curated start), and a curated start after its end raises.

The recorded staging-anchor regression stays in pipelines because it validates
its Wikidata Bronze producer schema. Standalone processing tests here use local
synthetic inputs; neither pipelines nor Django is a runtime/test dependency.

Source data is not redistributed. Natural Earth, Glottolog, Cliopatria and
Wikidata keep their upstream licenses and attribution; processing records retain
source provenance. See [NOTICE](NOTICE) for the code's extraction provenance.

## Development

This package is a member of the [the-music-tree-core](https://github.com/BehindTheMusicTree/the-music-tree-core)
uv workspace. From the repository root, `uv sync` installs it with the `processing` extra, `uv run pytest` runs the
tests of every package and `scripts/check.sh` runs lint and tests. Python 3.12 and 3.14 are supported. To check the
built distributions:

```bash
uv build --package the-music-tree-geohistory --out-dir dist/geohistory
bash scripts/check-geohistory-distributions.sh 3.12   # or 3.14
```

CI runs that script, which verifies base-wheel imports in an environment with no processing dependencies and runs the
test suite against the installed `processing` wheel outside the source checkout.

## Distribution

Published to PyPI as `the-music-tree-geohistory`. Release Please opens a release PR on `main` from the `feat:`, `fix:`
and `docs:` commits that touch `packages/geohistory`; CI auto-merges it, tags `geohistory-v<version>` and publishes the
wheel and sdist with Trusted Publishing. No GitHub Release is created and no runtime service or database is added.

Versions up to 0.10.1 were released as `the-music-tree-geography` (import `the_music_tree_geography`), from the repository
of the same name under `v<version>` tags.
Consumer version pins still require explicit approval; consumers can roll back by restoring their prior dependency
and lockfile together.
