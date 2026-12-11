# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Internal validation helpers shared across modules."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Collection, Hashable, Iterable, Mapping, Sequence
from operator import itemgetter
from typing import Any, TypeGuard

from ._typing import ElemNDT, ValT

__all__ = [
    '_build_key_groups',
    '_build_value_groups',
    '_check_all_scalars',
    '_check_all_tuples',
    '_check_tuple_len',
    '_is_mapping',
    '_parse_wildcard_pattern',
    '_validate_str_sequence',
]

_NON_SEQ_BYTES_STR_TYPES = (str, bytes, bytearray, memoryview)


def _is_obj_sequence(value: object) -> TypeGuard[Sequence[object]]:
    """Return whether `value` is a non-string, non-bytes sequence.

    Parameters
    ----------
    value : object

    Returns
    -------
    bool
    """
    return isinstance(value, Sequence) and not isinstance(value, _NON_SEQ_BYTES_STR_TYPES)


def _validate_str_sequence(value: object, attr_name: str) -> list[str] | None:
    """Validate and normalize an optional sequence of strings.

    Parameters
    ----------
    value : object
    attr_name : str

    Returns
    -------
    list of str or None

    Raises
    ------
    TypeError
        If `value` is not None and not a sequence of strings.
    """
    if value is None:
        return None
    if _is_obj_sequence(value) and all(isinstance(name, str) for name in value):
        return [name for name in value if isinstance(name, str)]
    raise TypeError(f'`{attr_name}` should be a sequence of strings')


def _check_all_scalars(elems: Iterable[object], *, noun: str = 'element') -> None:
    """Validate that all items in an iterable are 1-dim scalars (no iterables except string).

    Parameters
    ----------
    elems : iterable of object
    noun : str, default 'element'

    Raises
    ------
    TypeError
        If any item is a non-string iterable.
    """
    if any(isinstance(x, Iterable) and not isinstance(x, str) for x in elems):
        raise TypeError(f'input introduced non-scalar {noun}(s) (no iterables except string)')


def _check_all_tuples(elems: Collection[Any], *, noun: str = 'element') -> None:
    """Validate that all items in a collection are tuples containing 1-dim scalars.

    Parameters
    ----------
    elems : collection of object
    noun : str, default 'element'

    Raises
    ------
    TypeError
        If any item is not a tuple or contains non-scalar value(s).
    """
    if any(not isinstance(x, tuple) for x in elems):
        raise TypeError(f'input introduced non-tuple {noun}(s)')
    if any(isinstance(val, Iterable) and not isinstance(val, str) for x in elems for val in x):
        raise TypeError(f'tuple {noun}s must contain scalars (no iterables except string)')


def _check_tuple_len(
    elems: Collection[tuple[Any, ...]],
    *,
    expected: int | None = None,
    noun: str = 'element',
    cls_1d: str = 'IndexSet1D',
) -> int:
    """Validate uniform N-dim tuple length (>= 2) and return it.

    Parameters
    ----------
    elems : non-empty collection of tuple
    expected : int, optional
        Expected tuple length when validating additions to an already-populated container.
    noun : str, default 'element'
    cls_1d : str, default 'IndexSet1D'

    Returns
    -------
    int

    Raises
    ------
    ValueError
        If tuple lengths differ, are less than 2, or do not match `expected`.
    """
    it = iter(elems)
    first = next(it)
    tuplelen = len(first)
    if any(len(x) != tuplelen for x in it):
        raise ValueError(f'all tuple {noun}s must be of same length')
    if tuplelen < 2:
        raise ValueError(f'tuple {noun}s must have length >= 2; use {cls_1d} for 1-dim {noun}s')
    if expected is not None and tuplelen != expected:
        raise ValueError(
            f'input introduced tuple {noun}(s) of different length (should be {expected})'
        )
    return tuplelen


def _parse_wildcard_pattern(
    pattern: tuple[Any, ...],
    tuplelen: int,
    *,
    noun: str = 'element',
) -> tuple[tuple[int, ...], tuple[Any, ...]]:
    """Validate a wildcard pattern and extract concrete dimension indices and values.

    Parameters
    ----------
    pattern : tuple of Any
    tuplelen : int
    noun : str, default 'element'

    Returns
    -------
    tuple of (tuple of int, tuple of Any)
        Pair ``(indices, given)`` for non-wildcard dimensions.

    Raises
    ------
    TypeError
        If the pattern includes non-scalar(s).
    ValueError
        If pattern length mismatches `tuplelen`, or has no wildcards or all wildcards.
    """
    if any(isinstance(v, Iterable) and not isinstance(v, str) for v in pattern):
        raise TypeError('pattern values must be scalars (no iterables except string)')

    if len(pattern) != tuplelen:
        raise ValueError(f'pattern length must be the same as that of N-dim tuple {noun}s')

    indices = tuple(i for i, v in enumerate(pattern) if v != '*')
    if not indices:
        raise ValueError('pattern cannot have all wildcards')
    if len(indices) == tuplelen:
        raise ValueError('pattern cannot have no wildcards')

    given = tuple(v for v in pattern if v != '*')
    return indices, given


def _build_key_groups(
    keys: Iterable[ElemNDT], indices: tuple[int, ...]
) -> defaultdict[tuple[Hashable, ...], list[ElemNDT]]:
    """Group N-dim tuple keys by the values at `indices`.

    Parameters
    ----------
    keys : iterable of tuple
    indices : tuple of int

    Returns
    -------
    defaultdict of tuple to list of tuple
    """
    group: defaultdict[tuple[Hashable, ...], list[ElemNDT]] = defaultdict(list)
    if len(indices) == 1:
        idx = indices[0]
        for key in keys:
            group[(key[idx],)].append(key)
    else:
        getter = itemgetter(indices[0], indices[1], *indices[2:])
        for key in keys:
            group[getter(key)].append(key)
    return group


def _build_value_groups(
    items: Iterable[tuple[ElemNDT, ValT]], indices: tuple[int, ...]
) -> defaultdict[tuple[Hashable, ...], list[ValT]]:
    """Group mapping values by the key values at `indices`.

    Parameters
    ----------
    items : iterable of (tuple, Any)
    indices : tuple of int

    Returns
    -------
    defaultdict of tuple to list of Any
    """
    group: defaultdict[tuple[Hashable, ...], list[ValT]] = defaultdict(list)
    if len(indices) == 1:
        idx = indices[0]
        for key, val in items:
            group[(key[idx],)].append(val)
    else:
        getter = itemgetter(indices[0], indices[1], *indices[2:])
        for key, val in items:
            group[getter(key)].append(val)
    return group


def _is_mapping(obj: object) -> TypeGuard[Mapping[Any, Any]]:
    """Return whether `obj` is a Mapping instance.

    Parameters
    ----------
    obj : object

    Returns
    -------
    bool
    """
    return isinstance(obj, Mapping)
