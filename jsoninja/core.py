import copy
import re
from .exceptions import KeyNotFoundError, IndexOutOfRangeError, InvalidDataTypeError, InvalidPathError, MergeConflictError

def traverse_json(data, parent_key='', separator='.'):
    """
    Recursively traverse a nested JSON structure and yield paths and values.
    :param data: The JSON data (dict or list).
    :param parent_key: The accumulated key path.
    :param separator: The separator to join keys.
    :yield: (path, value) tuples.
    """
    if not isinstance(data, (dict, list, str, int, float, bool, type(None))):
        raise InvalidDataTypeError(type(data).__name__, "Unsupported data type for traverse_json.")
        
    if isinstance(data, dict):
        for key, value in data.items():
            new_key = f"{parent_key}{separator}{key}" if parent_key else str(key)
            yield from traverse_json(value, new_key, separator)
    elif isinstance(data, list):
        for index, value in enumerate(data):
            new_key = f"{parent_key}[{index}]"
            yield from traverse_json(value, new_key, separator)
    else:
        yield parent_key, data


def get_value_at_path(data, path, separator='.'):
    """
    Get the value at a given path in the JSON structure.
    :param data: The JSON data (dict or list).
    :param path: The path to the desired element.
    :param separator: The separator used in the path.
    :return: The value at the given path.
    """
    # Regular expression to match keys (e.g., "a") and indices (e.g., "[1]")
    pattern = re.compile(rf'[^{re.escape(separator)}\[\]]+|\[\d+\]')
    
    # Split the path into components
    components = pattern.findall(path)
    current = data
    
    for component in components:
        if component.startswith('[') and component.endswith(']'):
            # Extract the index from the brackets
            index = int(component[1:-1])
            if isinstance(current, list):
                try:
                    current = current[index]
                except IndexError:
                    raise IndexOutOfRangeError(index)
            else:
                raise InvalidDataTypeError(type(current).__name__, f"Index {index} accessed on non-list.")
        else:
            # Access the key in the dictionary
            if isinstance(current, dict):
                try:
                    current = current[component]
                except KeyError:
                    raise KeyNotFoundError(component)
            else:
                raise InvalidDataTypeError(type(current).__name__, f"Key {component} accessed on non-dictionary.")
    
    return current


def find_all_paths_for_element(file_data, target_key, path='', separator='.'):
    """
    Find all paths where the target key exists.
    :param file_data: The JSON data (dict or list).
    :param target_key: The target key to search for.
    :param path: The accumulated path so far.
    :param separator: The separator used in paths.
    :return: List of paths where the target key is found.
    """
    if not path and not isinstance(file_data, (dict, list)):
        raise InvalidDataTypeError(type(file_data).__name__, "Root data must be a dictionary or list.")

    result = []
    if isinstance(file_data, dict):
        for key, value in file_data.items():
            new_path = f"{path}{separator}{key}" if path else str(key)
            if key == target_key:
                result.append(new_path)
            if isinstance(value, (dict, list)):
                result.extend(find_all_paths_for_element(value, target_key, new_path, separator))

    elif isinstance(file_data, list):
        for index, item in enumerate(file_data):
            new_path = f"{path}[{index}]"
            result.extend(find_all_paths_for_element(item, target_key, new_path, separator))

    return result


def _find_value_of_element_recursive(target_key, data):
    if isinstance(data, dict):
        if target_key in data:
            return True, data[target_key]
        for value in data.values():
            found, result = _find_value_of_element_recursive(target_key, value)
            if found:
                return True, result
    elif isinstance(data, list):
        for item in data:
            found, result = _find_value_of_element_recursive(target_key, item)
            if found:
                return True, result
    return False, None


def find_value_of_element(target_key, data):
    """
    Recursively searches for the first occurrence of the target_key in the nested data structure (dict or list).
    Returns the value associated with the target_key or empty string '' if not found.
    """
    if not isinstance(data, (dict, list)):
        return ''
        
    found, result = _find_value_of_element_recursive(target_key, data)
    if found:
        return result
    return ''
    

def empty_all_the_values(data):
    """
    Recursively empties all values in a nested JSON structure.
    :param data: The JSON data (dict or list).
    :return: The modified data with all values replaced by empty strings.
    """
    if not isinstance(data, (dict, list)):
        raise InvalidDataTypeError(type(data).__name__, "Can only empty values in a dict or list.")
            
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                empty_all_the_values(value)
            else:
                data[key] = ""
        return data

    elif isinstance(data, list):
        for i, item in enumerate(data):
            if isinstance(item, (dict, list)):
                empty_all_the_values(item)
            else:
                data[i] = ""
        return data


def set_value_at_path(data, path, new_value, separator='.'):
    """
    Update a leaf value at a given dot-notation path.
    :param data: The JSON data (dict or list).
    :param path: The path to the desired element.
    :param new_value: The value to set.
    :param separator: The separator used in the path.
    :return: The mutated JSON data.
    """
    pattern = re.compile(rf'[^{re.escape(separator)}\[\]]+|\[\d+\]')
    components = pattern.findall(path)
    
    if not components:
        raise InvalidPathError("Path cannot be empty or invalid.")
        
    current = data
    
    # Traverse to the parent of the target node
    for component in components[:-1]:
        if component.startswith('[') and component.endswith(']'):
            index = int(component[1:-1])
            if isinstance(current, list):
                try:
                    current = current[index]
                except IndexError:
                    raise IndexOutOfRangeError(index)
            else:
                raise InvalidDataTypeError(type(current).__name__, f"Index {index} accessed on non-list.")
        else:
            if isinstance(current, dict):
                try:
                    current = current[component]
                except KeyError:
                    raise KeyNotFoundError(component)
            else:
                raise InvalidDataTypeError(type(current).__name__, f"Key {component} accessed on non-dictionary.")
                
    # Modify the target node
    last_component = components[-1]
    if last_component.startswith('[') and last_component.endswith(']'):
        index = int(last_component[1:-1])
        if isinstance(current, list):
            try:
                current[index] = new_value
            except IndexError:
                raise IndexOutOfRangeError(index)
        else:
            raise InvalidDataTypeError(type(current).__name__, f"Index {index} accessed on non-list.")
    else:
        if isinstance(current, dict):
            current[last_component] = new_value
        else:
            raise InvalidDataTypeError(type(current).__name__, f"Key {last_component} accessed on non-dictionary.")
            
    return data


def delete_at_path(data, path, separator='.'):
    """
    Remove the key/index at the given path from the structure.
    :param data: The JSON data (dict or list).
    :param path: The path to the element to delete.
    :param separator: The separator used in the path.
    :return: The mutated JSON data.
    """
    pattern = re.compile(rf'[^{re.escape(separator)}\[\]]+|\[\d+\]')
    components = pattern.findall(path)
    
    if not components:
        raise InvalidPathError("Path cannot be empty or invalid.")
        
    current = data
    
    # Traverse to the parent of the target node
    for component in components[:-1]:
        if component.startswith('[') and component.endswith(']'):
            index = int(component[1:-1])
            if isinstance(current, list):
                try:
                    current = current[index]
                except IndexError:
                    raise IndexOutOfRangeError(index)
            else:
                raise InvalidDataTypeError(type(current).__name__, f"Index {index} accessed on non-list.")
        else:
            if isinstance(current, dict):
                try:
                    current = current[component]
                except KeyError:
                    raise KeyNotFoundError(component)
            else:
                raise InvalidDataTypeError(type(current).__name__, f"Key {component} accessed on non-dictionary.")
                
    # Delete the target node
    last_component = components[-1]
    if last_component.startswith('[') and last_component.endswith(']'):
        index = int(last_component[1:-1])
        if isinstance(current, list):
            try:
                current.pop(index)
            except IndexError:
                raise IndexOutOfRangeError(index)
        else:
            raise InvalidDataTypeError(type(current).__name__, f"Index {index} accessed on non-list.")
    else:
        if isinstance(current, dict):
            try:
                del current[last_component]
            except KeyError:
                raise KeyNotFoundError(last_component)
        else:
            raise InvalidDataTypeError(type(current).__name__, f"Key {last_component} accessed on non-dictionary.")
            
    return data


def delete_key(data, target_key):
    """
    Recursively remove every occurrence of a key name anywhere in the structure.
    :param data: The JSON data (dict or list).
    :param target_key: The target key to remove.
    :return: The mutated JSON data.
    """
    if isinstance(data, dict):
        if target_key in data:
            del data[target_key]
        for key, value in list(data.items()):
            if isinstance(value, (dict, list)):
                delete_key(value, target_key)
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                delete_key(item, target_key)

    return data


def merge_json(base, override, on_conflict='overwrite'):
    """
    Deep merge two JSON objects. By default, override values win on conflict.

    Parameters:
      base (dict|list): The base JSON structure.
      override (dict|list): The JSON structure to merge in.
      on_conflict (str): Conflict resolution strategy:
        - 'overwrite' (default): override value wins
        - 'keep_original': base value is preserved
        - 'raise_error': raises MergeConflictError

    Returns:
      dict|list: A new merged JSON structure (base is not mutated).

    Raises:
      MergeConflictError: If on_conflict='raise_error' and a conflict occurs.
      ValueError: If on_conflict is not a recognized strategy.
    """
    valid_strategies = {'overwrite', 'keep_original', 'raise_error'}
    if on_conflict not in valid_strategies:
        raise ValueError(f"Unknown on_conflict strategy: '{on_conflict}'. "
                         f"Must be one of {valid_strategies}")

    result = copy.deepcopy(base)

    def _merge(a, b, path=''):
        if isinstance(a, dict) and isinstance(b, dict):
            for key in b:
                new_path = f"{path}.{key}" if path else str(key)
                if key in a:
                    a[key] = _merge(a[key], b[key], new_path)
                else:
                    a[key] = copy.deepcopy(b[key])
            return a

        if isinstance(a, list) and isinstance(b, list):
            return a + copy.deepcopy(b)

        if on_conflict == 'overwrite':
            return copy.deepcopy(b)
        elif on_conflict == 'keep_original':
            return a
        else:
            raise MergeConflictError(path, a, b)

    return _merge(result, override)
