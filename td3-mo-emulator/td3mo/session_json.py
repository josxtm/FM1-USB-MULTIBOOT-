"""Common JSON rules for producing and inspecting offline sessions."""
import json
import math


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def _finite(text):
    value = float(text)
    if not math.isfinite(value):
        raise ValueError('non-finite JSON value')
    return value


def decode(raw):
    return json.loads(raw, object_pairs_hook=_object, parse_float=_finite, parse_constant=_finite)
