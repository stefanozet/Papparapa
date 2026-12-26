"""The "5 anni" section: its own page and partita, and the rules of its games."""
from __future__ import annotations

import pytest

from app.games import GAMES
from app.games.catalog import baskets, copy_board, half, more, shadow, size_order

from .test_api import _register_and_verify, client

AGE5 = {"shadow", "half", "more", "size", "baskets", "copy"}


@pytest.fixture(scope="module")
def headers():
    return _register_and_verify("age5@example.com")


@pytest.fixture()
def child(headers):
    return client.post(
        "/api/profiles", json={"name": "Bea", "avatar": "🐞"}, headers=headers
    ).json()


def _right_answer(act):
    if act["kind"] != "copy":
        return act["answer"]
    cells = []
    for token in act["tokens"]:
        cells.append(next(
            i for i, g in enumerate(act["model"]) if g == token and i not in cells
        ))
    return cells


# --------------------------------------------------------------------------- #
# The section
# --------------------------------------------------------------------------- #
def test_catalogue_tells_the_section_of_every_game():
    by_key = {g["key"]: g for g in client.get("/api/games").json()["games"]}
    assert {k for k, g in by_key.items() if g["section"] == "age5"} == AGE5
    assert by_key["maze"]["section"] == "main"
    assert not any(by_key[k]["advanced"] for k in AGE5)


def test_section_has_its_own_partita(headers, child):
    def plan(section):
        url = f"/api/runs/plan?child_id={child['id']}&section={section}"
        return client.get(url, headers=headers)

    assert {e["key"] for e in plan("age5").json()["plan"]} == AGE5
    assert AGE5.isdisjoint(e["key"] for e in plan("main").json()["plan"])
    assert plan("nope").status_code == 404


def test_unknown_section_is_rejected_at_startup():
    from app.games.registry import _validate

    class Lost(type(GAMES["more"])):
        section = "nowhere"

    with pytest.raises(RuntimeError, match="unknown section"):
        _validate(Lost, None)


# --------------------------------------------------------------------------- #
# Shared criteria: ten distinct levels, authoritative scoring, ⭐ that count
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("key", sorted(AGE5))
def test_ten_levels_walk_ten_distinct_buckets(key):
    game = GAMES[key]
    by_level = {a["level"]: a["bucket"] for a in game.generate()}
    assert list(by_level.values()) == list(game.difficulty_buckets())
    assert len(set(by_level.values())) == 10
    assert game.calibrated is True


@pytest.mark.parametrize("key", sorted(AGE5))
def test_play_through_counts_for_the_total(key, headers, child):
    def play(answer_of, **extra):
        start = client.post(
            f"/api/games/{key}/start?child_id={child['id']}", headers=headers
        ).json()
        assert start["game"]["section"] == "age5"
        results = [{"id": a["id"], "answer": answer_of(a)} for a in start["activities"]]
        finish = client.post(
            f"/api/sessions/{start['session_id']}/finish",
            json={"results": results, "errors": 0, **extra},
            headers=headers,
        ).json()
        return start["activities"], finish

    _, wrong = play(lambda a: None)
    assert wrong["correct_count"] == 0 and wrong["score"] == 0

    acts, right = play(_right_answer)
    assert right["correct_count"] == len(acts)
    assert right["max_level"] == 10
    stats = client.get(f"/api/profiles/{child['id']}/stats", headers=headers).json()
    assert stats["total_score"] == right["score"] > 0


@pytest.mark.parametrize("key", sorted(AGE5))
def test_tutorial_can_be_solved(key):
    game = GAMES[key]
    act = game.tutorial()
    assert act["kind"] == game.kind
    assert game.validate(act, _right_answer(act))


# --------------------------------------------------------------------------- #
# Each game's own rules (several batches: generation is random)
# --------------------------------------------------------------------------- #
def _many(key, rounds=20):
    return [a for _ in range(rounds) for a in GAMES[key].generate()]


@pytest.mark.parametrize("key,module", [("shadow", shadow), ("half", half)])
def test_disguised_pictures_have_one_right_option(key, module):
    family = {p: i for i, f in enumerate(module.FAMILIES) for p in f}
    assert len(family) == sum(map(len, module.FAMILIES))      # no picture twice
    for act in _many(key):
        assert act["stimulus"] == [act["options"][act["answer"]]]
        assert len(set(act["options"])) == len(act["options"])
        assert act.get("stimulus_look") or act.get("options_look")
        families = {family[o] for o in act["options"]}
        assert len(families) == (1 if "near" in act["bucket"] else len(act["options"]))


def test_crocodile_group_is_strictly_the_biggest():
    for act in _many("more"):
        step = more.LADDER[act["bucket"]]
        counts = sorted(map(len, act["options"]), reverse=True)
        assert len(act["options"][act["answer"]]) == counts[0] <= step["max"]
        assert counts[0] - counts[1] == step["gap"]
        assert counts[-1] >= 1 and len(set(counts)) == len(counts) == step["options"]


def test_size_order_follows_the_direction():
    for act in _many("size"):
        direction = size_order.LADDER[act["bucket"]][2]
        sizes = [act["items"][i]["size"] for i in act["answer"]]
        assert sizes == sorted(set(sizes), reverse=direction == "down")
        assert len(sizes) == len(act["items"])
        assert max(sizes) <= 3.95                             # fits its button


def test_baskets_take_only_their_own_category():
    for near in (baskets.FAR, *baskets.NEAR):
        flat = [o for c in near for o in c]
        assert len(flat) == len(set(flat))                    # unambiguous
    groups = [set(c) for c in baskets.FAR] + [set(c) for f in baskets.NEAR for c in f]
    for act in _many("baskets"):
        assert set(act["answer"]) == set(range(len(act["baskets"])))
        shown = act["items"] + [e for b in act["baskets"] for e in b]
        assert len(shown) == len(set(shown))                  # no object twice
        for item, b in zip(act["items"], act["answer"]):
            assert any({item, *act["baskets"][b]} <= g for g in groups)


def test_copy_accepts_any_cell_for_identical_objects_only():
    game = GAMES["copy"]
    act = {"model": ["⭐", None, "⭐", None], "tokens": ["⭐", "⭐"]}
    assert game.validate(act, [0, 2]) and game.validate(act, [2, 0])
    assert not game.validate(act, [0, 0])                     # same cell twice
    assert not game.validate(act, [0])                        # stopped too early
    assert not game.validate(act, [0, -2])                    # no negative indexing
    mixed = {"model": ["⭐", None, "🐸", None], "tokens": ["🐸", "⭐"]}
    assert game.validate(mixed, [2, 0]) and not game.validate(mixed, [0, 2])
    for a in _many("copy"):
        size, n, _ = copy_board.LADDER[a["bucket"]]
        assert len(a["model"]) == size * size <= 9            # keys 1-9 reach all
        assert sorted(filter(None, a["model"])) == sorted(a["tokens"])
        assert len(a["tokens"]) == n
