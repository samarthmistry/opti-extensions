# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Internal validation helpers shared across modules."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TypeGuard

__all__ = ['_validate_str_sequence']


def _is_obj_sequence(value: object) -> TypeGuard[Sequence[object]]:
    """Return whether `value` is a non-string, non-bytes sequence.

    Parameters
    ----------
    value : object

    Returns
    -------
    bool
    """
    return isinstance(value, Sequence) and not isinstance(value, (str, bytes))


def _validate_str_sequence(value: object, attr_name: str) -> list[str] | None:
    """Validate and copy a sequence of strings or None.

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
        If `value` is neither None nor a sequence of strings.
    """
    if value is None:
        return None
    if _is_obj_sequence(value) and all(isinstance(name, str) for name in value):
        return [name for name in value if isinstance(name, str)]
    raise TypeError(f'`{attr_name}` should be a sequence of strings')
