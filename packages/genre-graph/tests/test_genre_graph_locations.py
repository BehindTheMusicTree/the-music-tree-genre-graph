"""Optional `locations` (origins and anchors) on genre nodes (graph contract 9, additive)."""

import json
from copy import deepcopy
from pathlib import Path

import pytest
from the_music_tree_genre_graph import GenreGraph, GraphValidationError
from the_music_tree_genre_graph.graph import QUERY_RELATIONS, SELECTION_SCOPES, with_derived_umbrellas

TWO_PLACES = [
    {"kind": "origin", "placeId": "Q262", "sources": ["P495"]},
    {"kind": "origin", "placeId": "Q142", "sources": ["curation"]},
    {"kind": "anchor", "placeId": "Q262", "sources": ["P276"]},
    {"kind": "anchor", "placeId": "Q28227", "sources": ["place_anchorings", "P2596"]},
]


@pytest.fixture
def payload():
    return json.loads((Path(__file__).parent / "fixtures/genre_graph/regional-v2.json").read_text())


def node(payload, key):
    return next(item for item in payload["nodes"] if item["id"] == f"LOCAL:{key}")


def location(kind="origin", place_id="Q262", sources=("P495",)):
    return {"kind": kind, "placeId": place_id, "sources": list(sources)}


def provenance(key):
    return {"decisionId": key, "source": "fixture", "rationale": "Synthetic test decision"}


def relation(child, parent, kind="classification"):
    return {
        "childId": f"LOCAL:{child}",
        "parentId": f"LOCAL:{parent}",
        "type": kind,
        "provenance": provenance(f"{kind}-{child}-{parent}"),
    }


@pytest.mark.parametrize("key", ["reggae", "breton-rock"])
def test_several_origins_and_anchors_are_accepted_and_kept(payload, key):
    node(payload, key)["locations"] = TWO_PLACES
    graph = GenreGraph(payload)
    assert graph.to_payload() == payload
    assert graph.node(f"LOCAL:{key}")["locations"] == TWO_PLACES


def test_origin_and_anchor_leave_scope_and_derivation_alone():
    rai = [location("origin", "Q262"), location("anchor", "Q28227", ["place_anchorings"])]
    jazz = [location("origin", "Q30")]
    algerian_jazz = [location("anchor", "Q262", ["place_anchorings"])]
    payload = with_derived_umbrellas(
        {
            "contractVersion": 9,
            "curationExportedOn": "2026-11-14T00:00:00Z",
            "nodes": [
                {"id": "LOCAL:music-of-algeria", "name": "Music of Algeria", "isOverview": True},
                {"id": "LOCAL:jazz", "name": "Jazz", "isOverview": False, "locations": jazz},
                {"id": "LOCAL:algerian-jazz", "name": "Algerian jazz", "isOverview": False, "locations": algerian_jazz},
                {"id": "LOCAL:rai", "name": "Raï", "isOverview": False, "locations": rai},
            ],
            "relations": [
                relation("algerian-jazz", "music-of-algeria"),
                relation("algerian-jazz", "jazz", "derivation"),
                relation("rai", "music-of-algeria"),
            ],
            "globalRoots": [{"nodeId": "LOCAL:jazz", "provenance": provenance("jazz")}],
        }
    )
    graph = GenreGraph(payload)
    assert graph.to_payload() == payload
    assert graph.node("LOCAL:rai")["locations"] == rai
    assert graph.state("LOCAL:jazz") == "global"
    assert graph.state("LOCAL:algerian-jazz") == "regional"
    assert graph.parents("LOCAL:algerian-jazz", "derivation") == {"LOCAL:jazz"}


@pytest.mark.parametrize("place_id", ["Q33946@1918", "Q1@-27", "stan1293"])
def test_accepted_place_ids(payload, place_id):
    node(payload, "reggae")["locations"] = [location(place_id=place_id)]
    GenreGraph(payload)


@pytest.mark.parametrize(
    "locations",
    [
        [],
        [location(kind="birth")],
        [{"kind": "origin", "placeId": "Q262"}],
        [{"kind": "origin", "sources": ["P495"]}],
        [{"placeId": "Q262", "sources": ["P495"]}],
        [{**location(), "name": "Algeria"}],
        [location(place_id="ne:x")],
        [location(place_id="Q33946@0")],
        [location(place_id="Q262\n")],
        [location(place_id="Q33946@1918\n")],
        [location(sources=[])],
        [location(sources=["P495", "P495"])],
        [location(sources=[""])],
    ],
)
def test_malformed_locations_are_rejected(payload, locations):
    node(payload, "reggae")["locations"] = locations
    with pytest.raises(GraphValidationError, match="Invalid graph contract"):
        GenreGraph(payload)


def test_locations_on_an_overview_are_rejected(payload):
    node(payload, "brittany")["locations"] = [location()]
    with pytest.raises(GraphValidationError, match="Invalid graph contract"):
        GenreGraph(payload)


def test_repeated_kind_and_place_is_rejected(payload):
    node(payload, "reggae")["locations"] = [location(), location(sources=["curation"])]
    with pytest.raises(GraphValidationError, match="Duplicate location in LOCAL:reggae") as error:
        GenreGraph(payload)
    assert error.value.paths == (("LOCAL:reggae",),)


def test_locations_do_not_affect_the_graph(payload):
    located = deepcopy(payload)
    for item in located["nodes"]:
        if not item["isOverview"]:
            item["locations"] = TWO_PLACES
    plain, graph = GenreGraph(payload), GenreGraph(located)
    for node_id in plain.node_ids:
        assert graph.state(node_id) == plain.state(node_id)
        assert graph.regions(node_id) == plain.regions(node_id)
        for view in QUERY_RELATIONS:
            assert graph.ancestors(node_id, view) == plain.ancestors(node_id, view)
            assert graph.descendants(node_id, view) == plain.descendants(node_id, view)
            if view != "restricted":
                assert graph.parents(node_id, view) == plain.parents(node_id, view)
                assert graph.children(node_id, view) == plain.children(node_id, view)
        for scope in SELECTION_SCOPES:
            assert graph.selected_nodes(node_id, scope=scope) == plain.selected_nodes(node_id, scope=scope)
    assert graph.reduced_regional_relations() == plain.reduced_regional_relations()
