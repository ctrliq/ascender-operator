#!/usr/bin/python
#
# Read an extra_settings value written for the Python application.

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import ast
import json
import math


def _finite(value):
    """Whether every number in value is one JSON can hold."""
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, complex):
        return False
    if isinstance(value, (list, tuple, set, frozenset)):
        return all(_finite(v) for v in value)
    if isinstance(value, dict):
        return all(_finite(k) and _finite(v) for k, v in value.items())
    return True


def _jsonable(value):
    """Tuples and sets as the lists JSON has for them."""
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_jsonable(v) for v in value]
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    return value


def python_literal(value):
    """The value a string means as a Python literal, or the string itself.

    A value in extra_settings used to be a piece of Python in a settings file:
    "'DEBUG'" a string, "500" a number, "True" a boolean, "None" nothing. Such
    a literal is taken as what it says. Anything else, such as plain text
    ("DEBUG", "Notice: contact support") or a literal JSON cannot hold, is
    kept as the string it is.
    """
    if not isinstance(value, str):
        return value
    try:
        parsed = ast.literal_eval(value.strip())
    except Exception:  # SyntaxError, ValueError, MemoryError, RecursionError
        return value
    if isinstance(parsed, bytes) or not _finite(parsed):
        return value
    parsed = _jsonable(parsed)
    try:
        json.dumps(parsed, allow_nan=False)
    except (TypeError, ValueError):
        return value
    return parsed


class FilterModule(object):
    ''' Python literal filter '''

    def filters(self):
        return {
            'python_literal': python_literal,
        }
