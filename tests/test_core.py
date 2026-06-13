import pytest
from jsoninja.core import *
from jsoninja.exceptions import InvalidDataTypeError, KeyNotFoundError, IndexOutOfRangeError, InvalidPathError, MergeConflictError

def test_traverse_json():
    data = {"a": {"b": [1, 2], "c": 3}}
    expected = [
        ("a.b[0]", 1),
        ("a.b[1]", 2),
        ("a.c", 3)
    ]
    assert list(traverse_json(data)) == expected

def test_get_value_at_path():
    data = {"a": {"b": [1, 2], "c": 3}}
    assert get_value_at_path(data, "a.b[1]") == 2
    assert get_value_at_path(data, "a.c") == 3

def test_get_value_at_path_exceptions():
    data = {"a": {"b": [1, 2], "c": 3}}
    # Missing key
    with pytest.raises(KeyNotFoundError):
        get_value_at_path(data, "a.z")
    # Index out of range
    with pytest.raises(IndexOutOfRangeError):
        get_value_at_path(data, "a.b[5]")
    # Bad access (index on dict)
    with pytest.raises(InvalidDataTypeError):
        get_value_at_path(data, "a.c[0]")


# Test Case: Key Found in a Flat Dictionary
def test_find_value_in_flat_dict():
    data = {"a": 1, "b": 2, "c": 3}
    assert find_value_of_element("b", data) == 2

# Test Case: Key Not Found in a Flat Dictionary
def test_find_value_not_found_in_flat_dict():
    data = {"a": 1, "b": 2, "c": 3}
    assert find_value_of_element("d", data) == ''

# Test Case: Key Found in a Nested Dictionary
def test_find_value_in_nested_dict():
    data = {"a": {"b": {"c": 42}}}
    assert find_value_of_element("c", data) == 42

# Test Case: Key Not Found in a Nested Dictionary
def test_find_value_not_found_in_nested_dict():
    data = {"a": {"b": {"c": 42}}}
    assert find_value_of_element("d", data) == ''

# Test Case: Key Found in a List of Dictionaries
def test_find_value_in_list_of_dicts():
    data = [{"a": 1}, {"b": 2}, {"c": 3}]
    assert find_value_of_element("b", data) == 2

# Test Case: Key Not Found in a List of Dictionaries
def test_find_value_not_found_in_list_of_dicts():
    data = [{"a": 1}, {"b": 2}, {"c": 3}]
    assert find_value_of_element("d", data) == ''

# Test Case: Key Found in a Deeply Nested Structure
def test_find_value_in_deeply_nested_structure():
    data = {
        "a": {
            "b": [
                {"c": 1},
                {"d": 2},
                {"e": {"f": 42}}
            ]
        }
    }
    assert find_value_of_element("f", data) == 42

# Test Case: Key Not Found in a Deeply Nested Structure
def test_find_value_not_found_in_deeply_nested_structure():
    data = {
        "a": {
            "b": [
                {"c": 1},
                {"d": 2},
                {"e": {"f": 42}}
            ]
        }
    }
    assert find_value_of_element("g", data) == ''

# Test Case: Empty Data Structure
def test_find_value_in_empty_data():
    data = {}
    assert find_value_of_element("a", data) == ''

# Test Case: Non-Dict/Non-List Input
def test_find_value_in_non_dict_non_list():
    data = "invalid"
    assert find_value_of_element("a", data) == ''

# Test Case: Multiple Matches (Returns First Occurrence)
def test_find_value_with_multiple_matches():
    data = {"a": 1, "b": {"a": 2}, "c": [{"a": 3}, {"d": 4}]}
    assert find_value_of_element("a", data) == 1  # Returns the first occurrence

# Test Case: Exception Handling
def test_find_value_exception_handling():
    data = {"a": {"b": {"c": 42}}}
    # Simulate an exception by passing an invalid data type
    assert find_value_of_element("c", "invalid_data") == ''


# Test Case: Key Found in a Flat Dictionary
def test_find_all_paths_in_flat_dict():
    data = {"a": 1, "b": 2, "c": 3}
    result = find_all_paths_for_element(data, "b")
    assert result == ["b"]

# Test Case: Key Not Found in a Flat Dictionary
def test_find_all_paths_not_found_in_flat_dict():
    data = {"a": 1, "b": 2, "c": 3}
    result = find_all_paths_for_element(data, "d")
    assert result == []

# Test Case: Key Found in a Nested Dictionary
def test_find_all_paths_in_nested_dict():
    data = {"a": {"b": {"c": 42}}}
    result = find_all_paths_for_element(data, "c")
    assert result == ["a.b.c"]

# Test Case: Key Not Found in a Nested Dictionary
def test_find_all_paths_not_found_in_nested_dict():
    data = {"a": {"b": {"c": 42}}}
    result = find_all_paths_for_element(data, "d")
    assert result == []

# Test Case: Key Found in a List of Dictionaries
def test_find_all_paths_in_list_of_dicts():
    data = [{"a": 1}, {"b": 2}, {"c": 3}]
    result = find_all_paths_for_element(data, "b")
    assert result == ["[1].b"]

# Test Case: Key Not Found in a List of Dictionaries
def test_find_all_paths_not_found_in_list_of_dicts():
    data = [{"a": 1}, {"b": 2}, {"c": 3}]
    result = find_all_paths_for_element(data, "d")
    assert result == []

# Test Case: Key Found in a Deeply Nested Structure
def test_find_all_paths_in_deeply_nested_structure():
    data = {
        "a": {
            "b": [
                {"c": 1},
                {"d": 2},
                {"e": {"f": 42}}
            ]
        }
    }
    result = find_all_paths_for_element(data, "f")
    assert result == ["a.b[2].e.f"]

# Test Case: Key Not Found in a Deeply Nested Structure
def test_find_all_paths_not_found_in_deeply_nested_structure():
    data = {
        "a": {
            "b": [
                {"c": 1},
                {"d": 2},
                {"e": {"f": 42}}
            ]
        }
    }
    result = find_all_paths_for_element(data, "g")
    assert result == []

# Test Case: Multiple Matches (Returns All Paths)
def test_find_all_paths_with_multiple_matches():
    data = {"a": 1, "b": {"a": 2}, "c": [{"a": 3}, {"d": 4}]}
    result = find_all_paths_for_element(data, "a")
    assert result == ["a", "b.a", "c[0].a"]

# Test Case: Empty Data Structure
def test_find_all_paths_in_empty_data():
    data = {}
    result = find_all_paths_for_element(data, "a")
    assert result == []

# Test Case: Non-Dict/Non-List Input
def test_find_all_paths_in_non_dict_non_list():
    data = "invalid"
    with pytest.raises(InvalidDataTypeError):
        find_all_paths_for_element(data, "a")

# Test Case: Custom Separator
def test_find_all_paths_with_custom_separator():
    data = {"a": {"b": {"c": 42}}}
    result = find_all_paths_for_element(data, "c", separator="/")
    assert result == ["a/b/c"]

def test_find_all_paths_exception_handling():
    # Simulate an exception by passing an invalid data type
    with pytest.raises(InvalidDataTypeError):
        find_all_paths_for_element("invalid_data", "c")




# Test Case: Empty All Values in a Flat Dictionary
def test_empty_flat_dict():
    data = {"a": 1, "b": "hello", "c": True}
    expected = {"a": "", "b": "", "c": ""}
    assert empty_all_the_values(data) == expected

# Test Case: Empty All Values in a Nested Dictionary
def test_empty_nested_dict():
    data = {"a": {"b": 42, "c": "world"}, "d": True}
    expected = {"a": {"b": "", "c": ""}, "d": ""}
    assert empty_all_the_values(data) == expected

# Test Case: Empty All Values in a List
def test_empty_list():
    data = [1, "hello", True]
    expected = ["", "", ""]
    assert empty_all_the_values(data) == expected

# Test Case: Empty All Values in a Nested List
def test_empty_nested_list():
    data = [1, [2, {"a": 42}], [{"b": "world"}]]
    expected = ["", ["", {"a": ""}], [{"b": ""}]]
    assert empty_all_the_values(data) == expected

# Test Case: Empty All Values in a Mixed Structure
def test_empty_mixed_structure():
    data = {
        "a": 1,
        "b": {"c": 42, "d": [1, 2, {"e": "hello"}]},
        "f": [True, {"g": "world"}],
    }
    expected = {
        "a": "",
        "b": {"c": "", "d": ["", "", {"e": ""}]},
        "f": ["", {"g": ""}],
    }
    assert empty_all_the_values(data) == expected

# Test Case: Empty an Already Empty Dictionary
def test_empty_already_empty_dict():
    data = {}
    expected = {}
    assert empty_all_the_values(data) == expected

# Test Case: Empty an Already Empty List
def test_empty_already_empty_list():
    data = []
    expected = []
    assert empty_all_the_values(data) == expected

# Test Case: Handle Non-Dict/Non-List Input
def test_empty_non_dict_non_list():
    data = "invalid"
    with pytest.raises(InvalidDataTypeError):
        empty_all_the_values(data)

# Test Case: Exception Handling
def test_empty_exception_handling():
    # Simulate an exception by passing an invalid input type
    with pytest.raises(InvalidDataTypeError):
        empty_all_the_values(123)

# Test Case: Falsy matches shouldn't be ignored
def test_find_value_falsy_matches():
    data = {"a": {"b": 0, "c": False, "d": ""}}
    assert find_value_of_element("b", data) == 0
    assert find_value_of_element("c", data) is False
    assert find_value_of_element("d", data) == ""


# --- Tests for set_value_at_path ---

def test_set_value_at_path_dict():
    data = {"a": {"b": 1, "c": 2}}
    assert set_value_at_path(data, "a.b", 99) == {"a": {"b": 99, "c": 2}}
    assert data["a"]["b"] == 99  # mutates in place

def test_set_value_at_path_list():
    data = {"user": {"scores": [10, 20]}}
    assert set_value_at_path(data, "user.scores[1]", 99) == {"user": {"scores": [10, 99]}}

def test_set_value_at_path_new_key():
    data = {"a": {"b": 1}}
    assert set_value_at_path(data, "a.c", 2) == {"a": {"b": 1, "c": 2}}

def test_set_value_at_path_exceptions():
    data = {"a": {"b": [1, 2]}}
    # Invalid path
    with pytest.raises(InvalidPathError):
        set_value_at_path(data, "", 99)
    # Missing parent key
    with pytest.raises(KeyNotFoundError):
        set_value_at_path(data, "x.y", 99)
    # Index out of range
    with pytest.raises(IndexOutOfRangeError):
        set_value_at_path(data, "a.b[5]", 99)
    # Bad access type
    with pytest.raises(InvalidDataTypeError):
        set_value_at_path(data, "a.b.c", 99)


# --- Tests for delete_at_path ---

def test_delete_at_path_dict():
    data = {"a": {"b": 1, "c": 2}}
    assert delete_at_path(data, "a.b") == {"a": {"c": 2}}

def test_delete_at_path_list():
    data = {"a": [10, 20, 30]}
    assert delete_at_path(data, "a[1]") == {"a": [10, 30]}

def test_delete_at_path_exceptions():
    data = {"a": {"b": [1, 2]}}
    # Invalid path
    with pytest.raises(InvalidPathError):
        delete_at_path(data, "")
    # Missing parent key
    with pytest.raises(KeyNotFoundError):
        delete_at_path(data, "x.y")
    # Missing target key
    with pytest.raises(KeyNotFoundError):
        delete_at_path(data, "a.c")
    # Index out of range
    with pytest.raises(IndexOutOfRangeError):
        delete_at_path(data, "a.b[5]")


# --- Tests for delete_key ---

def test_delete_key_flat():
    data = {"id": 1, "name": "Alice"}
    assert delete_key(data, "id") == {"name": "Alice"}

def test_delete_key_nested():
    data = {"id": 1, "user": {"id": 2, "name": "Alice"}}
    assert delete_key(data, "id") == {"user": {"name": "Alice"}}

def test_delete_key_list():
    data = [{"id": 1, "val": "a"}, {"id": 2, "val": "b"}]
    assert delete_key(data, "id") == [{"val": "a"}, {"val": "b"}]

def test_delete_key_mixed():
    data = {
        "id": 1,
        "items": [
            {"id": 2, "name": "item1"},
            {"id": 3, "name": "item2", "details": {"id": 4, "desc": "none"}}
        ]
    }
    expected = {
        "items": [
            {"name": "item1"},
            {"name": "item2", "details": {"desc": "none"}}
        ]
    }
    assert delete_key(data, "id") == expected


# --- Phase 5: merge_json ---

def test_merge_json_simple():
    """Test basic merge with overwrite strategy."""
    base = {"a": 1, "b": 2}
    override = {"b": 3, "c": 4}
    result = merge_json(base, override)
    assert result == {"a": 1, "b": 3, "c": 4}


def test_merge_json_nested():
    """Test nested dict merge."""
    base = {"a": {"b": 1, "c": 2}}
    override = {"a": {"c": 99, "d": 3}}
    result = merge_json(base, override)
    assert result == {"a": {"b": 1, "c": 99, "d": 3}}


def test_merge_json_lists():
    """Test lists are concatenated during merge."""
    base = {"items": [1, 2]}
    override = {"items": [3, 4]}
    result = merge_json(base, override)
    assert result == {"items": [1, 2, 3, 4]}


def test_merge_json_keep_original():
    """Test keep_original strategy preserves base values."""
    base = {"a": 1}
    override = {"a": 99}
    result = merge_json(base, override, on_conflict='keep_original')
    assert result == {"a": 1}


def test_merge_json_raise_error():
    """Test raise_error strategy raises MergeConflictError."""
    base = {"a": 1}
    override = {"a": 99}
    with pytest.raises(MergeConflictError):
        merge_json(base, override, on_conflict='raise_error')


def test_merge_json_type_mismatch():
    """Test type mismatch is handled as conflict."""
    base = {"a": 1}
    override = {"a": [1, 2, 3]}
    result = merge_json(base, override)
    assert result == {"a": [1, 2, 3]}


def test_merge_json_non_destructive():
    """Test base is not mutated."""
    base = {"a": 1, "b": {"c": 2}}
    original = {"a": 1, "b": {"c": 2}}
    override = {"b": {"c": 99}}
    merge_json(base, override)
    assert base == original


def test_merge_json_empty():
    """Test merge with empty dicts."""
    assert merge_json({}, {"a": 1}) == {"a": 1}
    assert merge_json({"a": 1}, {}) == {"a": 1}
    assert merge_json({}, {}) == {}


def test_merge_json_deep_nesting():
    """Test deep nested merge."""
    base = {"level1": {"level2": {"level3": 1, "keep": 2}}}
    override = {"level1": {"level2": {"level3": 99, "new": 3}}}
    result = merge_json(base, override)
    assert result == {"level1": {"level2": {"level3": 99, "keep": 2, "new": 3}}}


def test_merge_json_invalid_strategy():
    """Test invalid on_conflict raises ValueError."""
    with pytest.raises(ValueError):
        merge_json({"a": 1}, {"a": 2}, on_conflict='invalid')