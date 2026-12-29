import json

from app.validation import MAX_DEPTH, has_nul, problems, prune, too_deep


def test_prune_keeps_zero_false_and_whitespace_values():
    assert prune({"a": 0, "b": False, "c": " "}) == {"a": 0, "b": False, "c": " "}


def test_prune_drops_null_blank_and_emptied_objects_recursively():
    data = {"a": None, "b": "", "c": {"d": None, "e": {"f": ""}}, "g": {"h": 1}}
    assert prune(data) == {"g": {"h": 1}}


def test_prune_cleans_inside_lists_without_dropping_items():
    assert prune({"items": [{"x": "", "y": 2}, {"x": 1}]}) == {"items": [{"y": 2}, {"x": 1}]}


def test_prune_does_not_mutate_its_input():
    data = {"a": {"b": ""}, "c": [{"d": None}]}
    snapshot = {"a": {"b": ""}, "c": [{"d": None}]}
    prune(data)
    assert data == snapshot


def test_problems_reports_slash_prefixed_paths_sorted_and_empty_object_fails():
    found = problems({})
    assert found
    assert all(item["path"].startswith("/") and item["message"] for item in found)
    paths = [item["path"] for item in found]
    assert paths == sorted(paths, key=lambda p: p.split("/"))
    assert problems({"brand": "x"}) != []


def test_has_nul_finds_nul_in_values_keys_and_nested_lists():
    assert has_nul({"a": "x\x00y"})
    assert has_nul({"a\x00": 1})
    assert has_nul({"a": [{"b": ["ok", "bad\x00"]}]})
    assert not has_nul({"a": ["fine", {"b": 1, "c": None}], "d": 2.5})


def nested(levels):
    value = {}
    for _ in range(levels - 1):
        value = {"k": value}
    return value


def test_too_deep_allows_exactly_the_maximum_and_rejects_one_more():
    assert not too_deep(nested(MAX_DEPTH))
    assert too_deep(nested(MAX_DEPTH + 1))
    assert too_deep({"a": [[[nested(MAX_DEPTH)]]]})
    assert not too_deep("text")


def test_prune_keeps_empty_lists_and_list_items_that_become_empty_objects():
    assert prune({"a": [], "b": [{}, {"x": ""}], "c": {"d": {"e": None}}}) == {"a": [], "b": [{}, {}]}


def test_prune_leaves_null_and_blank_list_items_in_place():
    assert prune({"a": [None, "", {"b": None}]}) == {"a": [None, "", {}]}


def test_prune_keeps_nonempty_lists_of_scalars_untouched():
    assert prune({"a": [1, "x", True, 0.5]}) == {"a": [1, "x", True, 0.5]}


def test_prune_cleans_objects_inside_nested_lists_and_returns_scalars_unchanged():
    data = {"a": [[{"x": "", "y": 1}], [None, {"z": None}]]}
    assert prune(data) == {"a": [[{"y": 1}], [None, {}]]}
    assert prune(5) == 5
    assert prune("text") == "text"
    assert prune(None) is None


def test_problems_is_empty_for_the_demo_clinic_and_for_its_pruned_copy():
    import json
    from pathlib import Path

    sample = json.loads((Path(__file__).resolve().parents[2] / "clients" / "demo-meridian" / "clinic.json").read_text())
    assert problems(sample) == []
    assert problems(prune(sample)) == []


def test_problems_entries_have_path_and_message_and_come_back_in_path_order():
    found = problems({"brand": "x", "contact": "y"})
    assert found
    assert all(set(item) == {"path", "message"} for item in found)
    assert all(item["path"].startswith("/") and item["message"] for item in found)
    assert [i["path"] for i in found] == sorted(i["path"] for i in found)


def test_has_nul_and_too_deep_accept_scalars_and_empty_containers():
    for value in ("text", 0, None, [], {}, [[]], {"a": {}}):
        assert not has_nul(value)
        assert not too_deep(value)


def test_prune_is_idempotent_and_keeps_key_order():
    data = {"z": 1, "a": {"y": "", "b": 2, "c": {"d": None}}, "m": [{"q": "", "r": 3}]}
    once = prune(data)
    assert prune(once) == once
    assert list(once) == ["z", "a", "m"]
    assert list(once["a"]) == ["b"]


def test_too_deep_counts_alternating_lists_and_objects_the_same_way():
    value = "leaf"
    for level in range(MAX_DEPTH):
        value = [value] if level % 2 else {"k": value}
    assert too_deep(value) is False
    assert too_deep([value]) is True
    assert too_deep({"k": value}) is True


def test_problems_gives_the_same_result_on_repeated_calls_and_does_not_mutate_input():
    data = {"brand": {"name": 5}, "contact": []}
    snapshot = json.loads(json.dumps(data))
    first = problems(data)
    assert first and problems(data) == first
    assert data == snapshot


def test_too_deep_counts_list_only_nesting_at_the_same_limit():
    def listed(levels):
        value = []
        for _ in range(levels - 1):
            value = [value]
        return value

    assert not too_deep(listed(MAX_DEPTH))
    assert too_deep(listed(MAX_DEPTH + 1))


def test_has_nul_finds_nul_in_a_value_nested_beyond_the_depth_limit():
    deep = "bad\x00"
    for _ in range(MAX_DEPTH + 10):
        deep = {"k": [deep]}
    assert too_deep(deep)
    assert has_nul(deep)
