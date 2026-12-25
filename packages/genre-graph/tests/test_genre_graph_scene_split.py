"""A genre with a scene child has exactly two lineage children: one commercial and one underground."""

import pytest
from the_music_tree_genre_graph import GenreGraph, GraphValidationError, scene_split_error

STRAY = "can't be its direct child"
DUPLICATE = "already has a commercial scene child"
MISSING = "exactly one commercial and one underground"


def ref(key):
    return f"LOCAL:{key.lower()}"


def provenance(key):
    return {"decisionId": key, "source": "fixture", "rationale": "Synthetic test decision"}


def genre(key, scene=None):
    node = {"id": ref(key), "name": key, "isOverview": False}
    if scene is not None:
        node["scene"] = scene
    return node


def relation(child, parent, kind="classification"):
    decision = f"{child}-{parent}-{kind}"
    return {"childId": ref(child), "parentId": ref(parent), "type": kind, "provenance": provenance(decision)}


def build(nodes, relations, roots=("P",)):
    return {
        "contractVersion": 9,
        "curationExportedOn": "2026-11-14T00:00:00Z",
        "nodes": nodes,
        "relations": relations,
        "globalRoots": [{"nodeId": ref(key), "provenance": provenance(key)} for key in roots],
    }


def split(*children):
    """P with one direct child per (key, scene) pair."""
    return build(
        [genre("P"), *(genre(key, scene) for key, scene in children)],
        [relation(key, "P") for key, _ in children],
    )


VALID = (("C", "commercial"), ("U", "underground"))


@pytest.mark.parametrize(
    ("children", "complete_message", "partial_message"),
    [
        (VALID, None, None),
        ((("C", "commercial"),), MISSING, None),
        ((("C", "commercial"), ("D", "commercial")), DUPLICATE, DUPLICATE),
        ((*VALID, ("X", None)), STRAY, STRAY),
        ((("C", "commercial"), ("D", "commercial"), ("X", None)), STRAY, STRAY),
        ((("X", None), ("Y", None)), None, None),
    ],
    ids=["valid", "missing", "duplicate", "stray", "stray_before_duplicate", "no_scene"],
)
def test_scene_split(children, complete_message, partial_message):
    partial = scene_split_error("P", dict(children), complete=False)
    if partial_message is None:
        assert partial is None
    else:
        assert partial_message in partial
    if complete_message is None:
        GenreGraph(split(*children))
    else:
        with pytest.raises(GraphValidationError, match=complete_message):
            GenreGraph(split(*children))


def test_refusal_names_the_parent_and_every_child_relation():
    with pytest.raises(GraphValidationError) as caught:
        GenreGraph(split(("U", "underground"), ("C", "commercial"), ("X", None)))
    assert str(caught.value).startswith(f"{ref('P')} is split")
    assert caught.value.paths == tuple((ref(key), ref("P")) for key in ("C", "U", "X"))


def test_regional_expression_of_the_split_genre_is_not_a_child():
    payload = split(*VALID)
    payload["nodes"] += [
        {"id": ref("France"), "name": "France", "isOverview": True, "isUmbrella": True},
        genre("French-P"),
    ]
    payload["relations"] += [relation("French-P", "France"), relation("French-P", "P", "expression")]
    GenreGraph(payload)


def test_secondary_classification_child_counts_whatever_its_display_parent():
    payload = split(*VALID)
    payload["nodes"] += [genre("Q"), {**genre("X"), "displayParentId": ref("Q")}]
    payload["relations"] += [relation("X", "Q"), relation("X", "P")]
    payload["globalRoots"].append({"nodeId": ref("Q"), "provenance": provenance("Q")})
    with pytest.raises(GraphValidationError, match=STRAY):
        GenreGraph(payload)


def test_merge_that_takes_a_child_out_of_a_split_is_refused_and_replace_keeps_the_split():
    payload = split(*VALID)
    payload["nodes"] += [genre("Other"), genre("T")]
    payload["relations"] += [relation("T", "Other")]
    payload["globalRoots"].append({"nodeId": ref("Other"), "provenance": provenance("Other")})
    graph = GenreGraph(payload)
    with pytest.raises(GraphValidationError, match=MISSING):
        graph.merged(ref("C"), ref("T"), provenance("m"))
    replaced = graph.merged(ref("C"), ref("T"), provenance("m"), operation="replace")
    assert replaced.node(ref("T"))["scene"] == "commercial"
    assert replaced.parents(ref("T"), "lineage") == {ref("P")}
