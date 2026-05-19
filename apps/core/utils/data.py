"""Data manipulation and transformation utilities."""

import json
from typing import Any, Dict, Generator, List, Set, Tuple, Union
import logging

logger = logging.getLogger(__name__)


def pretty_json(data: Any, max_length: int = 1000000) -> str:
    """
    Convert a Python object to a formatted JSON string safely.
    
    Args:
        data: The object to serialize to JSON.
        max_length: Maximum allowed JSON string length. Defaults to 1MB.
    
    Returns:
        A formatted JSON string with 2-space indentation.
    
    Raises:
        TypeError: If the object is not JSON serializable.
        ValueError: If the resulting JSON exceeds max_length.
    """
    try:
        result = json.dumps(data, indent=2, ensure_ascii=False)
        if len(result) > max_length:
            raise ValueError(f"JSON output exceeds maximum length: {len(result)}")
        return result
    except TypeError as e:
        logger.error(f"JSON serialization failed: {str(e)}")
        raise


def merge_dicts(a: Dict[str, Any], b: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge two dictionaries with values from b overriding a.
    
    Args:
        a: The base dictionary.
        b: The dictionary whose values override those in a.
    
    Returns:
        A new dictionary containing merged key-value pairs.
    """
    result = a.copy()
    result.update(b)
    return result


def flatten(items: Union[List, Tuple, Set]) -> Generator[Any, None, None]:
    """
    Flatten a nested iterable (lists, tuples, or sets).
    
    Recursively flattens nested iterables and yields individual items.
    
    Args:
        items: A nested iterable structure.
    
    Yields:
        Individual non-iterable items from the nested structure.
    
    Example:
        >>> list(flatten([1, [2, [3, 4]], 5]))
        [1, 2, 3, 4, 5]
    """
    for item in items:
        if isinstance(item, (list, tuple, set)):
            yield from flatten(item)
        else:
            yield item
