# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Common methods for custom mappings having IndexSet keys."""

from __future__ import annotations

from collections.abc import (
    Hashable,
    ItemsView,
    Iterable,
    Iterator,
    KeysView,
    Mapping,
    Sequence,
    ValuesView,
)
from typing import TYPE_CHECKING, Any, ClassVar, Literal, TypeGuard, overload

from typing_extensions import Unpack

from ._helpers import (
    _build_key_groups,
    _is_mapping,
    _parse_wildcard_pattern,
    _validate_str_sequence,
)
from ._index_sets import IndexGroup, IndexSet1D, IndexSetND
from ._typing import (
    DefaultT,
    Elem1DT,
    ElemNDT,
    ElemT,
    SequenceNotStr,
    Ts,
    ValT,
)

if TYPE_CHECKING:
    from ._typing import MinimalRepresentationPrinter


class DictBaseMixin(Mapping[ElemT, ValT]):
    """Base mixin class to define common methods for custom mappings having IndexSet keys."""

    __slots__ = ()

    _is_nd: ClassVar[bool] = False
    _data: dict[ElemT, ValT]
    _value_name: str | None

    @property
    def value_name(self) -> str | None:
        """Name to refer to Dict values.

        Not used internally, and solely for user reference.

        Returns
        -------
        str or None
        """
        return self._value_name

    @value_name.setter
    def value_name(self, new: str | None) -> None:
        match new:
            case None | str():
                self._value_name = new
            case _:
                raise TypeError('`value_name` should be a string')

    def _get_repr_header(self) -> str:
        # Header for repr.
        return f'{self.__class__.__name__}:'

    def __repr__(self) -> str:
        # Printable string representation.
        return f'{self._get_repr_header()}\n{self._data.__repr__()}'

    def _repr_pretty_(self, p: MinimalRepresentationPrinter, cycle: bool) -> None:
        # Pretty repr for IPython.
        # https://ipython.readthedocs.io/en/stable/api/generated/IPython.lib.pretty.html#extending
        p.text(f'{self._get_repr_header()}\n')
        p.pretty(self._data)

    def __getitem__(self, key: ElemT, /) -> ValT:
        return self._data[key]

    def __iter__(self) -> Iterator[ElemT]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __contains__(self, key: object, /) -> bool:
        return key in self._data

    def __eq__(self, other: object, /) -> bool:
        if not _is_mapping(other):
            return NotImplemented
        if _is_dict_base(other):
            if self._is_nd != other._is_nd:
                return False
            return self._data == other._data
        if isinstance(other, dict):
            return self._data == other
        return dict(other.items()) == self._data

    def keys(self) -> KeysView[ElemT]:
        """Return a view object displaying the keys.

        Returns
        -------
        KeysView
        """
        return self._data.keys()

    def values(self) -> ValuesView[ValT]:
        """Return a view object displaying the values.

        Returns
        -------
        ValuesView
        """
        return self._data.values()

    def items(self) -> ItemsView[ElemT, ValT]:
        """Return a view object displaying key-value pairs.

        Returns
        -------
        ItemsView
        """
        return self._data.items()

    @overload
    def get(self, key: ElemT, default: None = None, /) -> ValT | None: ...  # numpydoc ignore=GL08

    @overload
    def get(self, key: ElemT, default: ValT, /) -> ValT: ...  # numpydoc ignore=GL08

    @overload
    def get(self, key: ElemT, default: DefaultT, /) -> ValT | DefaultT: ...  # numpydoc ignore=GL08

    def get(self, key: ElemT, default: DefaultT | None = None, /) -> ValT | DefaultT | None:
        """Get the value for the specified key, or the default if not found.

        Parameters
        ----------
        key : key
        default : Any, optional

        Returns
        -------
        Any
        """
        return self._data.get(key, default)


class Dict1DMixin(DictBaseMixin[Elem1DT, ValT]):
    """Mixin class to define common methods for mappings with 1-dim scalar keys."""

    __slots__ = ()

    _is_nd: ClassVar[bool] = False
    _key_name: str | None

    @property
    def key_name(self) -> str | None:
        """Name to refer to 1-dim scalar keys.

        Not used internally, and solely for user reference.

        Returns
        -------
        str or None
        """
        return self._key_name

    @key_name.setter
    def key_name(self, new: str | None) -> None:
        match new:
            case None | str():
                self._key_name = new
            case _:
                raise TypeError('`key_name` should be a string')

    def _get_repr_header(self) -> str:
        # Header for repr.
        if self.key_name is not None and self.value_name is not None:
            return f'{self.__class__.__name__}: {self.key_name} -> {self.value_name}'
        return super()._get_repr_header()

    def lookup(self, key: Elem1DT) -> ValT | Literal[0]:
        """Get the value for the specified key, or zero if it is not found.

        Parameters
        ----------
        key : key

        Returns
        -------
        Any or ``0``
        """
        return self.get(key, 0)

    def to_indexset(self) -> IndexSet1D[Elem1DT]:
        """Return a new IndexSet1D containing the keys of the mapping.

        The new IndexSet1D preserves key insertion order and inherits ``key_name`` as its
        ``name``.

        Returns
        -------
        IndexSet1D
        """
        return IndexSet1D._from_validated(list(self._data), set(self._data), name=self._key_name)


class DictNDMixin(DictBaseMixin[ElemNDT, ValT]):
    """Mixin class to define common methods for mappings with N-dim tuple keys."""

    __slots__ = ()

    _is_nd: ClassVar[bool] = True
    _key_names: list[str] | None
    _tuplelen: int | None
    _index_groups: dict[tuple[int, ...], IndexGroup[ElemNDT]]

    @property
    def key_names(self) -> Sequence[str] | None:
        """Names to refer to each dimension of N-dim tuple keys.

        Not used internally, and solely for user reference.

        Returns
        -------
        sequence of str or None
        """
        return self._key_names.copy() if self._key_names is not None else None

    @key_names.setter
    def key_names(self, new: SequenceNotStr[str] | None) -> None:
        self._key_names = _validate_str_sequence(new, 'key_names')

    def _get_repr_header(self) -> str:
        # Header for repr.
        if self.key_names is not None and self.value_name is not None:
            return f'{self.__class__.__name__}: ({", ".join(self.key_names)}) -> {self.value_name}'
        return super()._get_repr_header()

    def lookup(self: DictNDMixin[tuple[Unpack[Ts]], ValT], *key: Unpack[Ts]) -> ValT | Literal[0]:
        """Get the value for the specified key, or zero if it is not found.

        Parameters
        ----------
        *key : key

        Returns
        -------
        Any or ``0``

        Raises
        ------
        LookupError
            If the Dict is empty.
        TypeError
            If the key includes non-scalar(s).
        ValueError
            If the key length is not the same as that of N-dim tuple keys.
        """
        if self._tuplelen is None:
            raise LookupError(f'{self.__class__.__name__} is empty')
        if any((isinstance(k, Iterable) and not isinstance(k, str)) for k in key):
            raise TypeError('lookup key must be scalars (no iterables except string)')
        if len(key) != self._tuplelen:
            raise ValueError('lookup key length must be the same as that of N-dim tuple keys')
        return self.get(key, 0)

    def to_indexset(self) -> IndexSetND[ElemNDT]:
        """Return a new IndexSetND containing the tuple keys of the mapping.

        The new IndexSetND preserves key insertion order and inherits ``key_names`` as its
        ``names``.

        Returns
        -------
        IndexSetND
        """
        return IndexSetND._from_validated(
            list(self._data),
            set(self._data),
            names=self._key_names,
            tuplelen=self._tuplelen,
        )

    def _groupby_keys(self, *indices: int) -> IndexGroup[ElemNDT]:
        """Group keys by values at `indices`, caching results in `_index_groups`.

        Parameters
        ----------
        *indices : int
            Dimension indices to group on.

        Returns
        -------
        defaultdict of tuple to list of tuple
        """
        if indices in self._index_groups:
            return self._index_groups[indices]

        group = _build_key_groups(self._data, indices)
        self._index_groups[indices] = group
        return group

    def _get_matched_keys(self, *pattern: Any) -> list[ElemNDT]:
        """Return cached list of keys matching `pattern` without copying.

        Parameters
        ----------
        *pattern : Any
            Wildcard pattern with one entry per dimension.

        Returns
        -------
        list
            Matching keys (empty list if no match).

        Raises
        ------
        LookupError
            If the Dict is empty.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same length as the N-dim tuple keys, or has no wildcards or
            all wildcards.
        """
        if self._tuplelen is None:
            raise LookupError(f'{self.__class__.__name__} is empty')
        indices, given = _parse_wildcard_pattern(pattern, self._tuplelen, noun='key')
        matched = self._groupby_keys(*indices).get(given)
        return matched if matched is not None else []

    def _subset_keys(self, *pattern: Any) -> list[ElemNDT]:
        """Return a shallow copy of keys matching the wildcard pattern.

        Parameters
        ----------
        *pattern : Any
            Wildcard pattern with one entry per dimension.

        Returns
        -------
        list
            Matching keys in insertion order.
        """
        return self._get_matched_keys(*pattern).copy()

    def subset_keys(self, *pattern: Hashable) -> list[ElemNDT]:
        """Get a subset of the N-dim tuple keys of the Dict with a wildcard pattern.

        Parameters
        ----------
        *pattern : Any
            The pattern requires one value for each dimension of the N-dim tuple key. The
            single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        list

        Raises
        ------
        LookupError
            If the Dict is empty.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.
        """
        return self._subset_keys(*pattern)

    def _subset_values(self, *pattern: Any) -> list[ValT]:
        """Return Dict values for all keys matching the wildcard pattern.

        Parameters
        ----------
        *pattern : Any
            Wildcard pattern with one entry per dimension.

        Returns
        -------
        list
            Values corresponding to matching keys.
        """
        return [self._data[k] for k in self._get_matched_keys(*pattern)]

    def subset_values(self, *pattern: Hashable) -> list[ValT]:
        """Get Dict values for all keys that match the wildcard pattern.

        Parameters
        ----------
        *pattern : Any
            The pattern requires one value for each dimension of the N-dim tuple key. The
            single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        list

        Raises
        ------
        LookupError
            If the Dict is empty.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.
        """
        return self._subset_values(*pattern)


def _is_dict_base(obj: object) -> TypeGuard[DictBaseMixin[Any, Any]]:
    """Return whether `obj` is a DictBaseMixin instance.

    Parameters
    ----------
    obj : object

    Returns
    -------
    bool
    """
    return isinstance(obj, DictBaseMixin)
