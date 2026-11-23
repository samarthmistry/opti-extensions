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
from operator import itemgetter
from typing import TYPE_CHECKING, Any, Generic, Literal, NoReturn, TypeVar, overload

from typing_extensions import Unpack

from ._helpers import _validate_str_sequence
from ._index_sets import IndexSet1D, IndexSetBase, IndexSetND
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

IndexSetT = TypeVar('IndexSetT', bound=IndexSetBase[Any])


class DictBaseMixin(Mapping[ElemT, ValT], Generic[ElemT, ValT, IndexSetT]):
    """Base mixin class to define common methods for custom mappings having IndexSet keys."""

    _data: dict[ElemT, ValT]
    _indexset: IndexSetT

    def __getitem__(self, key: ElemT, /) -> ValT:
        return self._data[key]

    def __iter__(self) -> Iterator[ElemT]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __contains__(self, key: object, /) -> bool:
        return key in self._data

    def __repr__(self) -> str:
        return repr(self._data)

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

    def _reraise_exc_from_indexset(
        self, exception: Exception, /, *, caller: Literal['IndexSet1D', 'IndexSetND'] | None = None
    ) -> NoReturn:
        """Do not cascade to indexset trace; modify its exception message and re-raise it directly.

        Parameters
        ----------
        exception : Exception
        caller : str - "IndexSet1D" or "IndexSetND", optional

        Raises
        ------
        Exception
            Always; same type as `exception`, with a modified message.
        """
        msg = exception.args[0]
        msg = msg.replace('element', 'key')
        try:
            msg = msg.replace(self._indexset.__class__.__name__, self.__class__.__name__)
        except AttributeError:
            if caller:
                msg = msg.replace(caller, self.__class__.__name__)
        if self.__class__.__name__.startswith('ParamDict'):
            msg = msg.replace('IndexSet1D', 'ParamDict1D')
        raise exception.__class__(msg) from None


class Dict1DMixin(DictBaseMixin[Elem1DT, ValT, IndexSet1D[Elem1DT]]):
    """Mixin class to define common methods for mappings with 1-dim scalar keys."""

    _key_name: str | None
    _value_name: str | None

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
        if self.key_name is not None and self.value_name is not None:
            return f'{self.__class__.__name__}: {self.key_name} -> {self.value_name}'
        else:
            return f'{self.__class__.__name__}:'

    def __repr__(self) -> str:
        # Printable string representation.
        return f'{self._get_repr_header()}\n{super().__repr__()}'

    def _repr_pretty_(self, p: MinimalRepresentationPrinter, cycle: bool) -> None:
        # Pretty repr for IPython.
        # https://ipython.readthedocs.io/en/stable/api/generated/IPython.lib.pretty.html#extending
        p.text(f'{self._get_repr_header()}\n')
        p.pretty(dict(self))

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


class DictNDMixin(DictBaseMixin[ElemNDT, ValT, IndexSetND[ElemNDT]]):
    """Mixin class to define common methods for mappings with N-dim tuple keys."""

    _key_names: Sequence[str] | None
    _value_name: str | None

    @property
    def key_names(self) -> Sequence[str] | None:
        """Names to refer to each dimension of N-dim tuple keys.

        Not used internally, and solely for user reference.

        Returns
        -------
        sequence of str or None
        """
        return self._key_names

    @key_names.setter
    def key_names(self, new: SequenceNotStr[str] | None) -> None:
        self._key_names = _validate_str_sequence(new, 'key_names')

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
        if self.key_names is not None and self.value_name is not None:
            return f'{self.__class__.__name__}: ({", ".join(self.key_names)}) -> {self.value_name}'
        else:
            return f'{self.__class__.__name__}:'

    def __repr__(self) -> str:
        # Printable string representation.
        return f'{self._get_repr_header()}\n{super().__repr__()}'

    def _repr_pretty_(self, p: MinimalRepresentationPrinter, cycle: bool) -> None:
        # Pretty repr for IPython.
        # https://ipython.readthedocs.io/en/stable/api/generated/IPython.lib.pretty.html#extending
        p.text(f'{self._get_repr_header()}\n')
        p.pretty(dict(self))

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
        if not self._data:
            raise LookupError(f'{self.__class__.__name__} is empty')
        if any((isinstance(k, Iterable) and not isinstance(k, str)) for k in key):
            raise TypeError('lookup key must be scalars (no iterables except string)')
        if len(key) != self._indexset._tuplelen:
            raise ValueError('lookup key length must be the same as that of N-dim tuple keys')
        return self.get(key, 0)

    def _subset_keys(self, *pattern: Any) -> list[ElemNDT]:
        """Delegate key subsetting to the backing index-set.

        Parameters
        ----------
        *pattern : Any
            Wildcard pattern with one entry per dimension.

        Returns
        -------
        list
            Matching keys from ``_indexset``.

        Raises
        ------
        Exception
            Any exception from the index-set, re-raised with a modified message.
        """
        try:
            return self._indexset._subset(*pattern)
        except Exception as exc:
            self._reraise_exc_from_indexset(exc)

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
        keys = self._subset_keys(*pattern)
        match len(keys):
            case 0:
                res: list[ValT] = []
            case 1:
                res = [self[keys[0]]]
            case _:
                res = list(itemgetter(*keys)(self))

        return res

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
