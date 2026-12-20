from app.validation import prune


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
