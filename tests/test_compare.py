import json
import os
import pytest
from jsoninja.compare import compare_files
from jsoninja.exceptions import JSONFileNotFoundError, JSONParseError

@pytest.fixture
def create_temp_json_files():
    """Fixture to create temporary JSON files for testing."""
    json1 = {
        "name": "Alice",
        "age": 30,
        "city": "New York"
    }
    json2 = {
        "name": "Alice",
        "age": 31,
        "city": "New York",
        "country": "USA"
    }
    json3 = {
        "name": "Alice",
        "age": 30,
        "city": "Los Angeles"
    }

    # Create temporary JSON files
    with open('test1.json', 'w', encoding='utf-8') as f:
        json.dump(json1, f)
    with open('test2.json', 'w', encoding='utf-8') as f:
        json.dump(json2, f)
    with open('test3.json', 'w', encoding='utf-8') as f:
        json.dump(json3, f)

    yield  # This allows the test to run

    # Clean up the test files
    os.remove('test1.json')
    os.remove('test2.json')
    os.remove('test3.json')

def test_compare_files_identical(create_temp_json_files):
    """Test comparing two identical JSON files."""
    result = compare_files('test1.json', 'test1.json', isPath=True)
    assert isinstance(result, tuple) and len(result) == 2  # Ensure two values are returned
    output, summary = result
    assert isinstance(output, list)  # Ensure output is a list
    assert isinstance(summary, dict)  # Ensure summary is a dictionary
    assert summary == {"message": "No differences found. The JSON files are identical."}

def test_compare_files_differences(create_temp_json_files):
    """Test comparing two different JSON files."""
    result = compare_files('test1.json', 'test2.json', isPath=True)
    assert isinstance(result, tuple) and len(result) == 2  # Ensure two values are returned
    output, summary = result
    assert isinstance(output, list)  # Ensure output is a list
    assert isinstance(summary, dict)  # Ensure summary is a dictionary
    assert summary['added'] == 1
    assert summary['removed'] == 0
    assert summary['changed'] == 1
    assert summary['type_changed'] == 0

def test_compare_files_removed_key(create_temp_json_files):
    """Test comparing JSON files with a removed key."""
    result = compare_files('test1.json', 'test3.json', isPath=True)
    assert isinstance(result, tuple) and len(result) == 2  # Ensure two values are returned
    output, summary = result
    assert isinstance(output, list)  # Ensure output is a list
    assert isinstance(summary, dict)  # Ensure summary is a dictionary
    assert summary['added'] == 0
    assert summary['removed'] == 0
    assert summary['changed'] == 1
    assert summary['type_changed'] == 0

def test_compare_files_missing_file():
    """Test comparing JSON files where one is missing."""
    with pytest.raises(JSONFileNotFoundError):
        compare_files('non_existent.json', 'test1.json', isPath=True)

def test_compare_files_parse_error(create_temp_json_files):
    """Test comparing JSON files where one has invalid JSON structure."""
    with open('invalid.json', 'w') as f:
        f.write("{invalid json format]")
        
    with pytest.raises(JSONParseError):
        compare_files('invalid.json', 'test1.json', isPath=True)
        
    os.remove('invalid.json')


# --- Phase 4: ignore_keys ---

def test_compare_ignore_keys_top_level():
    """Test ignore_keys skips top-level keys."""
    json1 = {"id": 1, "name": "Alice", "updated_at": "2024-01-01"}
    json2 = {"id": 2, "name": "Alice", "updated_at": "2024-06-01"}
    output, summary = compare_files(json1, json2, ignore_keys=["id", "updated_at"])
    assert summary == {"message": "No differences found. The JSON files are identical."}
    assert output == []


def test_compare_ignore_keys_nested():
    """Test ignore_keys skips keys at any depth."""
    json1 = {"user": {"id": 1, "name": "Alice"}, "meta": {"id": 99}}
    json2 = {"user": {"id": 2, "name": "Alice"}, "meta": {"id": 100}}
    output, summary = compare_files(json1, json2, ignore_keys=["id"])
    assert summary == {"message": "No differences found. The JSON files are identical."}


def test_compare_ignore_keys_partial():
    """Test ignore_keys still reports differences on non-ignored keys."""
    json1 = {"id": 1, "name": "Alice", "age": 30}
    json2 = {"id": 1, "name": "Bob", "age": 30}
    output, summary = compare_files(json1, json2, ignore_keys=["id"])
    assert summary["changed"] == 1
    assert summary["added"] == 0
    assert summary["removed"] == 0


def test_compare_ignore_keys_empty_list():
    """Test ignore_keys with an empty list (no keys ignored)."""
    json1 = {"a": 1}
    json2 = {"a": 2}
    output, summary = compare_files(json1, json2, ignore_keys=[])
    assert summary["changed"] == 1


# --- Phase 4: ignore_order ---

def test_compare_ignore_order_primitives():
    """Test ignore_order ignores reordered primitive lists."""
    json1 = {"tags": ["python", "json", "utils"]}
    json2 = {"tags": ["utils", "json", "python"]}
    output, summary = compare_files(json1, json2, ignore_order=True)
    assert summary == {"message": "No differences found. The JSON files are identical."}


def test_compare_ignore_order_dicts():
    """Test ignore_order matches dicts by content regardless of order."""
    json1 = {"items": [{"id": 1, "val": "a"}, {"id": 2, "val": "b"}]}
    json2 = {"items": [{"id": 2, "val": "b"}, {"id": 1, "val": "a"}]}
    output, summary = compare_files(json1, json2, ignore_order=True)
    assert summary == {"message": "No differences found. The JSON files are identical."}


def test_compare_ignore_order_with_real_diff():
    """Test ignore_order still detects actual differences."""
    json1 = {"nums": [1, 2, 3]}
    json2 = {"nums": [1, 2, 4]}
    output, summary = compare_files(json1, json2, ignore_order=True)
    # 3 removed, 4 added
    assert summary["removed"] > 0
    assert summary["added"] > 0


def test_compare_ignore_order_off():
    """Test that without ignore_order, reordered lists are flagged."""
    json1 = {"tags": ["python", "json"]}
    json2 = {"tags": ["json", "python"]}
    output, summary = compare_files(json1, json2, ignore_order=False)
    assert summary["changed"] > 0


def test_compare_ignore_order_and_keys():
    """Test ignore_keys and ignore_order together."""
    json1 = {"id": 1, "items": [{"x": 1}, {"x": 2}]}
    json2 = {"id": 2, "items": [{"x": 2}, {"x": 1}]}
    output, summary = compare_files(json1, json2, ignore_keys=["id"], ignore_order=True)
    assert summary == {"message": "No differences found. The JSON files are identical."}
