"""Experimental D02.1 export guard. No inference, no change to sealed archives."""
import json
import re
from fractions import Fraction


class Token(str):
    """JSON number as written, distinct from a JSON string."""


PROFILE = re.compile(r'(-?)(0|[1-9][0-9]{0,8})(?:\.([0-9]{1,18}))?(?:[eE]([+-]?[0-9]{1,2}))?\Z')
FIXED = re.compile(r'(0|[1-9][0-9]{0,8})\.([0-9]{19,})\Z')
FIELDS = ('onset', 'end', 'duration')


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError('duplicate JSON key')
        obj[key] = value
    return obj


def reject_constant(value):
    raise ValueError('nonfinite JSON value: ' + value)


def parse_rows(raw):
    rows = json.loads(raw, parse_int=Token, parse_float=Token,
                      parse_constant=reject_constant, object_pairs_hook=unique)
    if not isinstance(rows, list) or any(type(row) is not dict for row in rows):
        raise ValueError('invalid event rows')
    return rows


def in_profile(raw):
    match = PROFILE.fullmatch(raw)
    if not match or len(raw) > 64:
        return False
    sign, whole, fraction, exponent = match.groups()
    return abs(int(exponent or '0')) <= 18 and (not sign or not int(whole + (fraction or '')))


def emission(value):
    if type(value) is not Token or len(value) > 64:
        raise ValueError('OUTSIDE_PROFILE: temporal token')
    if in_profile(value):
        return value
    match = FIXED.fullmatch(value)
    if not match:
        raise ValueError('OUTSIDE_PROFILE: temporal grammar')
    whole, fraction = match.groups()
    digits = whole + fraction
    significant = digits.lstrip('0').rstrip('0')
    if not significant:
        candidate = '0.0'
    else:
        exponent = len(whole) - (len(digits) - len(digits.lstrip('0'))) - 1
        candidate = significant[0] + ('.' + significant[1:] if len(significant) > 1 else '') + 'e' + str(exponent)
    if not in_profile(candidate) or Fraction(candidate) != Fraction(value):
        raise ValueError('OUTSIDE_PROFILE: exact conversion unavailable')
    return Token(candidate)


def accepted_times(raw, frames, rate):
    if type(frames) is not int or type(rate) is not int or frames <= 0 or rate <= 0:
        raise ValueError('invalid WAV geometry')
    result = []
    for row in parse_rows(raw):
        if any(key not in row for key in FIELDS):
            raise ValueError('missing temporal field')
        onset, end = (emission(row[key]) for key in FIELDS[:2])
        duration = None if row['duration'] is None else emission(row['duration'])
        if not 0 <= Fraction(onset) < Fraction(end) <= Fraction(frames, rate):
            raise ValueError('INTERVAL: exact audio support')
        if duration is not None and Fraction(duration) <= 0:
            raise ValueError('DURATION: nonpositive')
        result.append((onset, end, duration))
    return result


def encode(value, depth=0):
    """Same indentation as stock JSON, with explicit validated number tokens."""
    if type(value) is Token:
        if not in_profile(value):
            raise ValueError('unvalidated temporal token')
        return str(value)
    if isinstance(value, dict):
        entries = [json.dumps(k, ensure_ascii=False) + ': ' + encode(v, depth+1) for k, v in value.items()]
        left, right = '{', '}'
    elif isinstance(value, list):
        entries = [encode(v, depth+1) for v in value]
        left, right = '[', ']'
    else:
        return json.dumps(value, ensure_ascii=False, allow_nan=False)
    if not entries:
        return left + right
    pad = '  ' * (depth+1)
    return left + '\n' + pad + (',\n' + pad).join(entries) + '\n' + '  '*depth + right


def payload(result, times):
    """Apply exact tokens to accepted rows only; quarantine stays stock."""
    rows = result['candidates']
    accepted = [row for row in rows if row['quarantine'] is False]
    if len(accepted) != len(times):
        raise ValueError('accepted row count mismatch')
    replacement = []
    index = 0
    for row in rows:
        if row['quarantine'] is False:
            if row['archive_row'] != index:
                raise ValueError('accepted row identity mismatch')
            row = {**row, **dict(zip(FIELDS, times[index]))}
            index += 1
        replacement.append(row)
    return (encode({**result, 'candidates': replacement}) + '\n').encode('utf-8')
