# Semantic graph v2 contract

This contract prepares the multi-parent regional plan. `GenreGraph` validates an
in-memory snapshot. The Django storage that persisted it (separate tables, SQL selections,
migrations, PostgreSQL tests) moved to `grow-the-music-tree-api` with #876; this repository ships
only the pure package. The storage, migration and PostgreSQL sections below are the historical record
of that contract and are not shipped here. Endpoints, catalog migration and interfaces
remain to be adapted. The historical `genre_tree` contract and personal trees
keep using their current import. No producer may emit this new format before its
consumers are ready.

## Identities and relations

`contractVersion` (9; contracts 4 to 8 are rejected with "Invalid graph contract"), `curationExportedOn`, `nodes`, `relations` and `globalRoots`
are required. An explicitly empty root list is valid; a missing
configuration fails. Identities are QIDs or persistent `LOCAL:` identities,
independent of the label and of the display parent. Every node carries a required boolean `isOverview`; a node with `isOverview: false` is a genre. An overview has no type or provenance field (contract 8 removes `overviewType` and `overviewProvenance`); `isUmbrella` is required on an overview and must match its membership children, and is optional on a genre (absent means `false`).

An overview may carry an optional `place` anchor: the Wikidata place it is about (`id`, `name`, `isOngoing`, and optionally `kind`, `startYear`, `endYear` (never `0`, BCE years are negative), `enclosing` with its `id` and `name`, and `countries`, a non-empty list of `id` and `name` pairs with one entry per country `id`). `countries` holds every present-day country in which part of the place lies: it is complete or absent, never partial. `endYear` is forbidden while `isOngoing` is true. `place` is never allowed on a genre. It is evidence only: it adds no access and no relation, and the contract version stays 9. The display name of an overview is computed by Grow from the raw names and these anchors, not by the graph.

A genre (`isOverview: false`) may carry `locations`, the places it is linked to; an overview may not. The field is absent when there is none, and never empty.

```json
{
  "id": "LOCAL:rai", "name": "Raï", "isOverview": false,
  "locations": [
    {"kind": "anchor", "placeId": "Q28227", "sources": ["place_anchorings"]},
    {"kind": "origin", "placeId": "Q262", "sources": ["P495"]}
  ]
}
```

| Key | Rule |
| --- | --- |
| `kind` | `origin` (where the genre was born) or `anchor` (where it is rooted), required, independent of the genre's scope |
| `placeId` | Geohistory entity ID, required: a QID, a period of a split entity (`Q33946@1918`) or a Glottocode; `ne:` IDs are refused |
| `sources` | Required, non-empty list of unique non-empty strings |

`locations` holds only direct facts, what a claim or a curator says about this genre. Regional membership inherited from a parent stays readable through `regions()` and the `membership` view; a producer must not copy it here. Locations have no effect on scope, classification, ancestry, selection or umbrella flags. There is one entry per (`kind`, `placeId`): several sources of the same fact go in its `sources`. The same place may be both an origin and an anchor. Order has no meaning. `locations` differs from `place`, which names the place an overview is about; an origin keeps the period of a split entity, which `place` does not. The contract version stays 9.

| Child → parent relation | Scope | Role |
| --- | --- | --- |
| `classification` | Non-overview → non-overview of the same scope (global to global, regional to regional), non-overview → overview, overview → overview | A genre target is the lineage; an overview target is geography |
| `derivation` | Non-overview → non-overview of any scope (global or regional on either side), acyclic per relation; may share a directed pair with a `classification` or `expression` | Historical filiation; descriptive, no access, no song precedence |
| `influence` | Non-overview → non-overview, any pair, acyclic | Influence; descriptive, no access |
| `expression` | Regional non-overview → non-overview of any scope (global or regional original), one original per child, never also a `classification` or `influence` parent on the same pair; a `derivation` on it is independent | Regional expression of a style: the original's lineage and song precedence, never its regions |
| `succession` | Overview → overview, distinct, never also a `classification`; acyclic with `membership` | Predecessor overview → successor overview; not containment |

An overview cannot be classified under a non-overview genre, and no classification crosses scopes (regional copies included). `parents`, `children`, `ancestors`
and `descendants` take a view name:

| View | Content |
| --- | --- |
| `classification` | Every `classification` relation of the payload |
| `lineage` | `classification` with a genre target; each edge is computed `restricted` or `expression` |
| `membership` | `classification` with an overview target |
| `derivation`, `influence`, `succession` | The payload relations of the same name |
| `expression` | The payload `expression` relations (regional → global or regional original) |
| `restricted` | Computed: `membership` and `succession` plus the `restricted` lineage edges |

`derivation` implies influence, so the validator rejects an explicit `influence`
that doubles a `derivation` on the same directed pair. `classification` does not
imply influence: an explicit `influence` may coexist with it, and a
classification alone yields no influence. `derivation` may share a directed pair with `classification` or `expression`; the two records keep their own provenance and never grant each other's access. `expression` shares
no pair with `classification` or `influence`. Only a lineage edge counts toward
classification parent cardinality; an `expression` relation grants access to its original like a lineage edge.

Use `the-music-tree-genre-graph` 0.12.0 or later with this contract (the derivation and expression scope rules of contract 9 need 0.14.0; a derivation sharing a pair with a classification or expression needs the release that contains #420; `place.countries` and `locations` need the releases that add them, earlier ones refuse the payload; the scene-split
rule is checked from 0.18.0, earlier ones accept a broken split). Upgrade the graph
package explicitly in every consumer that resolves it. Regenerate
older snapshots that pair derivation with explicit influence before validating them
with the new runtime. Replay an affected archived revision under its original
runtime, or import a corrected snapshot as a new revision. For `locations`, every consumer that reads a payload upgrades before a producer emits the field (Grow before Gold); to roll back, stop emitting it first. The contract version stays 9, so it does not tell the two apart. Contract 9 accepts a derivation or influence in any scope and an expression of a regional original;
a derivation may share a pair with a classification or an expression; it stays historical, with no access. Contract 9 payloads with these rules need
the graph release that ships them (0.14.0 expected); an older validator rejects them, so the contract
version does not tell the two apart.

A regional expression is a regional genre whose identity is one original, global or regional, carried by an
explicit `expression` relation (French country → Country; J-pop → Pop). Before contract 9 it was a classification
under its style, which had replaced the former `expression_style` relation in contract 4. Contract 4
removed `anchoring` and the `expression` node kind; contract 5 replaces
`regional_membership` with `classification` to an overview and renames
`canonicalRoots` to `globalRoots` and the `canonical` state to `global`. Contract 6 replaces the node `kind` by the required boolean `isOverview`; an overview is always `regional` and is its own region. Contract 7 adds the `succession` relation: a historical overview points to the overview that replaced it (the USSR to Russia). It is not containment, so the "broader than its classification parent" check and the overview `isUmbrella` rule ignore it, while access, selection, normalization and region reduction climb it like a membership. Contract 8 removes `overviewType` and `overviewProvenance`; an overview is umbrella exactly when it has a membership child. Contract 9 adds the `expression` relation, takes the regional expression identity out of classification, keeps classification within one scope, and accepts derivation and influence in any scope.

Relations and global roots carry `decisionId`, `source` and `rationale`.
`displayParentId`, when present, designates a classification parent (or an
overview parent for an overview), or a `succession` parent; it never chooses the state or the population.
Unknown references, identity or relation duplicates, cycles and contradictions
fail before a snapshot is returned.

## Regions, state and edge kinds

All values are computed, in classification order (parents first). A supplied
`canonicalState`, `boundaries` or `isUnacceptedRoot` is refused by the schema.

1. **Own regions** `D(n)`: overviews that are direct `membership` parents of `n`.
2. **Regions** `R(n)` (`GenreGraph.regions`): `D(n)` when non-empty (localized genre);
   otherwise the union, reduced to the most specific, of the regions of its regional
   classification parents; otherwise empty.
3. **State** (`GenreGraph.state`): `regional` when `R(n)` is non-empty; `global` when
   `R(n)` is empty and `n` is a listed root or all its parents are global. Anything
   else is rejected ("genre without region or root"). An overview is always `regional` (`R(overview) = {overview}`); it is never a parent in the lineage view. A genre
   Classification parents share the child's state, so a genre never has both global and regional classification parents.
4. **Edge kind** (`GenreGraph.edge_kind(child, parent)`), with `r ⊑ s` meaning `r = s` or
   `s` is a regional-membership ancestor of `r`:

| Child | Parent | Edge |
| --- | --- | --- |
| global | global | `restricted` |
| regional | global | none: an `expression` relation (French country → Country), never a classification |
| regional | regional | none: an `expression` relation (J-pop → Pop), never a classification |
| regional, not localized | regional | `restricted` (its regions come from this edge) |
| localized, every region ⊑ a region of the parent | regional | `restricted` (Marseille rap → French rap) |
| localized, disjoint or partly overlapping regions | regional | `expression` (Belgian rap → French rap) |
| localized, strictly wider than the parent | regional | rejected, naming the edge |

`GenreGraph.expression_parents(node)` lists the originals of a node through `expression` relations, plus the regional lineage parents it is a boundary expression of.
`globalRoots` lists the lineage roots (genres with no `lineage` parent) that
start a global tree, each with its provenance; an entry that is unknown, duplicated, not a
genre, that has a lineage parent or that is a regional member is rejected.

## Selections and normalization

Access goes up through every lineage edge (restricted or expression), every `expression` relation and
through the overviews above `R(n)`. An expression therefore reaches the lineage of its
parent but never the parent's regions: the United States selects Country and Bluegrass
but not French country, and the United Kingdom does not select French drill.
Expression of expression is transitive with no extra edge. A node is selected by `n`
exactly when `n` is one of its access ancestors or `n` itself.

`selected_nodes(node, scope=...)` works on any node, global or regional:

| Scope | Attributable node set |
| --- | --- |
| `restricted` | The node and its descendants through restricted edges (and members, for an overview), limited to nodes that reach it by access |
| `extended` | Every access descendant |
| `expressions` | `extended − restricted`: the regional expressions only, without the node or its restricted subgenres (Country → French country, not Bluegrass) |

The contract 3 scopes `canonical` and `all` become `restricted` and `extended`; the old
`regional` scope is replaced by `expressions`. Without descendants, only the chosen node is kept.

`normalize_attributions` drops an attribution only when the surviving ones still
select it and everything above it. Access is not transitive through regions, so `{USA, French
country}` keeps both while `{Country, Bluegrass}` keeps Bluegrass. The topmost
nodes are examined first, so the result does not depend on input order.
Normalization precedes the computation of the directly attributed overviews that remain "to refine".

An overview is umbrella exactly when it has an accepted `membership` child (a genre or an overview classified under it), regardless of its display parent and of the number of songs. Overviews carry no type or provenance, and a childless overview is not umbrella, even if it was `current` before contract 8. A supplied `isUmbrella` flag that contradicts this is rejected.

A genre with a scene child is split: its lineage children are exactly one `commercial` and one `underground` genre,
whatever their `displayParentId`. Regional expressions and overview memberships are not lineage children. A broken split
is rejected. `scene_split_error(parent, scenes, complete=...)` gives the same rule to a consumer that holds only part of
the graph: `complete=False` accepts a scene that is still missing. `GenreGraph.merged` therefore refuses either operation
whose result breaks a split, such as one that takes a child out of a split or adds a child to one.

A genre may also be umbrella. Its flag is curated, never derived from its children,
but an umbrella genre must have at least one `classification` child: an umbrella
genre without one is rejected, so the curated flag must be removed or a child
restored. `GenreGraph.merged` keeps the target genre's own flag. Its `operation` decides whose placement survives:
`merge` (default) keeps the target's classification parents, display anchor and root status; `replace` hands
the source's to the target. Under both, the target keeps its own scene or takes the source's when it has none, and two different scenes are refused. The other identity's classification parents are dropped, and children and other relations move to the target. `locations` are united under both operations: one entry per (`kind`, `placeId`), with sources united.

Reduction applies only to the `membership` view, never to the lineage.
`ancestry_subgraph` returns the shared ancestor nodes and the `classification`
relations along the `restricted` view (membership and restricted lineage edges).

These functions work on concepts, not on catalog songs. Consumers must apply the
resulting sets and count distinct songs in SQL; summing per-attribution buckets
would be incorrect.

## Fixtures and validation

`packages/genre-graph/tests/fixtures/genre_graph/regional-v2.json` is synthetic. The musical names
are not an approved curation. The global-root tests also cover a 1,710-node graph
with a single listed root.

`observed-additional-children.json` freezes the 44 observations of
`/tmp/regional-staging-validation/leaf-cases.json`, a diagnostic of November 13, 2026.
SHA-256: `a3496975abd53eb0fa4752c6288b860f23a22d932976e574934f39a25b8b339b`.
Each observation is replayed with a different display parent and checks the
children, the selection and the umbrella flag. The replay's roles and types are
test inputs; they validate neither real chronology nor musical inclusion.
This replay does not claim to cover the whole pipeline of the historical diagnostic.

The C/X/M/R/E IDs in test names refer to the matrix
[`genre-graph-fixture-matrix.md`](genre-graph-fixture-matrix.md). The graph tests in
`packages/genre-graph/tests` cover the in-memory contract. Storage and PostgreSQL concurrency tests
now live with `grow-the-music-tree-api`. Catalog migration, consumer caches, geohistorical
decisions and the end-to-end replay remain open with their owners.

## Storage, concurrency and restoration

`replace_graph(key=..., payload=..., expected_revision=...)` validates the graph
before any write. Contract 8 payloads are rejected like the earlier contracts; no migration converts
stored contract 8 datasets, which stay in their stored contract until a contract 9 payload replaces them. `None` requires a creation; an existing revision requires the
token re-read by the client. The replacement keeps the concepts' permanent keys,
archives the payload and applies the closure differences in the same
transaction. Each removed concept requires an explicit decision
`{target: identity | null, provenance: {decisionId, source, rationale}}`. The
concept stays archived with `is_active=False`; reactivating it reuses its key.
Attributions are remapped in SQL to the explicit target, or removed for a null
target, keeping their history and all origin, destination and removal evidence.
No track is deleted.

A track carries at most one node per dataset. `GenreGraphAttribution.dataset` is
denormalized from the node and immutable (composite foreign key
`(dataset_id, node_id)`), and
`UNIQUE(dataset_id, track_id)` applies across the whole kit, including direct SQL
writes. `replace_track_attributions` and `restore_track_attributions` reject more
than one identity, and `publish_staged_attributions` rejects a staged set with
several nodes for the same track. Remapping a removal cannot create a duplicate:
the track had only one node, and it keeps only one, with the origin, destination
and removal evidence. Migration 0022 fails, naming the dataset and the track,
while duplicates exist; it never picks a node.

`select_tracks(tracks, *, node, scope, include_descendants)` takes the
already-loaded `GenreGraphNode` (read in the same snapshot as the result
evaluation) and issues no query at call time; an inactive node selects nothing,
and an invalid scope raises `GraphValidationError` (valid scopes: `restricted`,
`extended`, `expressions`; default `extended`). `select_tracks`, `effective_attributions` and
`tracks_needing_refinement` use SQL subqueries: they do not materialize track
populations in Python. `effective_attributions` returns the dataset's active
attributions (there is no longer any "more precise" normalization to do);
`tracks_needing_refinement` keeps the umbrella semantics. The queryset supplied
by the consumer keeps its access scope and its playability criteria. Counts use
distinct tracks, including when a node has several access paths.

To render several results with their tokens, evaluate all the querysets inside
`graph_read_snapshot()`, after authentication. This context
opens an outer REPEATABLE READ, READ ONLY transaction; readers can overlap and do
not block a concurrent publication. `graph_read_transaction(key=...)` also loads
the dataset in that snapshot, without `payload` (deferred); pass
`with_payload=True` to load it eagerly, and only read a deferred `payload` inside
the block. Nested read contexts share the snapshot; entering from an outer
transaction not owned by this context fails. Materialize the results before
leaving the context: a lazy queryset does not carry the snapshot.

Consumers that write attributions in bulk or delete attributed tracks must enter
`graph_write_transaction(key=..., expected_revision=...)` before locking or
modifying the tracks and their attributions. For several datasets, acquire these
contexts in key order. The attribution service already takes its locks in that
order. Triggers ensure invalidation for direct ORM/SQL writes, but cannot fix
their lock ordering: without this context, a concurrent write may be cancelled by
PostgreSQL for deadlock. The token checks the graph version; writes require
READ COMMITTED and are forbidden inside a read snapshot. Each attribution set
also has an `expected_assignment_revision`: `None` allows its first creation,
then the current token is mandatory, including after an explicit clearing. A
stale revision fails before the evidence is recorded.

`revision` identifies the graph; `membership_revision` invalidates the
populations. A graph replacement changes both. Attribution triggers change the
latter for inserts, updates and deletes, including bulk writes and cascading
track deletions. PostgreSQL transition tables limit invalidation to once
per dataset and SQL statement. A rollback cancels
the tokens along with the mutations. The concept and closure index is internal:
modifying it directly through ORM or SQL is not a graph-editing contract.
Changes to relations, global roots and types go through `replace_graph`.

`replace_track_attributions` requires a track with no owner, known identities, a
non-empty array of evidence per identity, the graph's current revision and the
attribution set's token. Each piece of evidence contains `decisionId`, `source`
and `rationale`. Its content is immutable within the dataset: reusing an
identifier with different content fails. An identical repetition, even with the
evidence in a different order, rewrites nothing. Previous and next states are
archived with their semantic identities and provenance, without FKs to the
concepts that may be removed. `restore_track_attributions` restores an explicit
snapshot; it refuses absent concepts and does not recreate a deleted track.
Archives and evidence refuse direct modifications and deletions. Direct ORM/SQL
mutations invalidate the tokens, but do not create the complete business
history: publications must use the services. `restore_graph` restores only the
graph: to restore both, first restore the necessary concepts, then the
attribution snapshots, in an enclosing transaction. Consumers must archive their
migration mappings and other projections separately.

## Python compatibility and installation

The package `the-music-tree-genre-graph`, in `packages/genre-graph`, accepts Python 3.12 and
depends only on `jsonschema`. Producers import `GenreGraph`,
`GraphValidationError` and `load_genre_graph_schema` from
`the_music_tree_genre_graph`. CI builds the wheel and the sdist and replays the graph tests
outside the workspace on Python 3.12 and 3.14, without Django. These checks validate the local
artifacts, not their availability on a public index.

The workspace's uv source is not passed on to consumer projects. A Git installation therefore
needs an explicit published source for the package. Publication and pin changes require a separate
release authorization.

Migration `0023` replaces the scopes `all`, `canonical` and `regional` with `restricted`,
`extended` and `expressions` and drops the old access rows. It does not convert stored payloads:
datasets and archived revisions stay in their earlier contract, the migration logs a warning per
dataset, and `merge_graph_nodes` and `restore_graph` fail with "re-import required". Re-import each
graph with `replace_graph` in contract 7 (until then `select_tracks` finds no descendants); the
identities that contract 4 removes (`expression` nodes, `anchoring` relations) need explicit
retirements. A genre with no region of its own and several regional parents has a `restricted`
edge to each of them, as the classification rule computes per edge. With `include_descendants=False`,
the `expressions` scope selects nothing, since it excludes the node itself.

Migration `0026` converts stored datasets and archived revisions between contract 4
and contract 5 in place, without changing their revision tokens, and renames the
node column `canonical_state` to `state`. It briefly drops the revision immutability
trigger and recreates it. The reverse direction is not validated: a contract 5 graph
with both `influence` and `classification` on one pair is invalid in contract 4.

Migration `0027` converts stored datasets and archived revisions from contract 5 to
contract 6 in place (`kind` becomes `isOverview`), sets the `state` of overview nodes to
`regional` and makes the column non-null. Reversing it restores `kind` and sets the state of
the overviews of each dataset back to `NULL`.

Migration `0028` converts stored datasets and archived revisions from contract 6 to
contract 7 in place: a `classification` between two overviews whose provenance decision is
`gold:lineage-succession` becomes `succession`, and each overview's `isUmbrella` is recomputed
(an overview with only succession children is no longer umbrella unless it is current). Reversing it
retypes every `succession` to `classification` (dropping one that duplicates a classification) and
recomputes `isUmbrella`. Stored access rows are recomputed by the next publication.
The criteria tree name `canonical` is now `global`; the criteria table belongs to the
consumer, which needs its own migration (see the fixture application's `0027`).

Migration `0032` converts stored datasets and archived revisions from contract 7 to contract 8 in place:
`overviewType` and `overviewProvenance` are removed from every overview, and each overview's `isUmbrella` is
recomputed from its membership children, so a `current` overview without members stops being umbrella. The dataset
`contract_version` and the `is_umbrella` column of the nodes present in the current revision are then resynced;
inactive nodes absent from it are left as they are, and `replace_graph` rewrites them on reactivation. Neither
`revision` nor `membership_revision` changes, as in `0026` to `0028`. Reversing it restores every overview as
`historical` with provenance `migration:0032-reverse`. This is lossy: the original types and provenances are not
recoverable. The flags are unchanged, since a historical overview is umbrella exactly when it has members.

Migration `0024` removes restricted access rows that are absent from extended access and changes
the membership revision of affected datasets. It is irreversible; restore a database backup to
return to the previous schema and access index.

Migration `0020` refuses a downgrade if the evidence or history storage is
populated: flattening several pieces of evidence would destroy provenance.
Application-level restoration of the graph and attributions remains a forward
operation; a physical return to the earlier schema requires a database backup
taken before migration.

## Categories

The payload and `GenreGraph` expose no category; the terms below are derived from `isOverview`,
`state` and the lineage edges, and are used in documentation and by consumers.

- **global**: `state == "global"`.
- **overview**: `isOverview`; always `regional`.
- **expression** (transitive): a regional non-overview genre whose lineage, itself or an ancestor
  through `lineage` edges, carries at least one `expression` relation or `expression` edge. French country is an expression
  of Country, J-pop of Pop, and Belgian rap, under French rap, inherits the expression of Rap.
- **vernacular**: a regional non-overview genre whose whole lineage stays `restricted`
  (Country as a member of the USA, Bluegrass under Country, fado).
