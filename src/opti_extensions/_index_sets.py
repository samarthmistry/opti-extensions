# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""IndexSet data structures."""

from __future__ import annotations

import sys
from collections import defaultdict
from collections.abc import (
    Callable,
    Hashable,
    Iterable,
    Iterator,
    MutableSequence,
    Sequence,
)
from itertools import product
from typing import (
    TYPE_CHECKING,
    Any,
    SupportsIndex,
    TypeAlias,
    TypeGuard,
    cast,
    overload,
)

from typing_extensions import Self, override

from ._helpers import (
    _NON_SEQ_BYTES_STR_TYPES,
    _build_key_groups,
    _check_all_scalars,
    _check_all_tuples,
    _check_tuple_len,
    _parse_wildcard_pattern,
    _validate_str_sequence,
)
from ._typing import (
    Elem1DT,
    Elem1DU,
    ElemNDT,
    ElemNDU,
    ElemT,
    SequenceNotStr,
    SupportsRichComparison,
)

if TYPE_CHECKING:
    import pandas as pd

    from ._typing import MinimalRepresentationPrinter

IndexGroup: TypeAlias = defaultdict[tuple[Hashable, ...], list[ElemT]]


def _is_non_str_iterable(value: object) -> TypeGuard[Iterable[Any]]:
    """Return whether `value` is an iterable other than `str`.

    Parameters
    ----------
    value : object

    Returns
    -------
    bool
    """
    return isinstance(value, Iterable) and not isinstance(value, str)


def _is_tuple(value: object) -> TypeGuard[tuple[Any, ...]]:
    """Return whether `value` is a `tuple`.

    Parameters
    ----------
    value : object

    Returns
    -------
    bool
    """
    return isinstance(value, tuple)


def _is_indexset_nd(obj: object) -> TypeGuard[IndexSetND[Any]]:
    """Return whether `obj` is an `IndexSetND` instance.

    Parameters
    ----------
    obj : object

    Returns
    -------
    bool
    """
    return isinstance(obj, IndexSetND)


class IndexSetBase(MutableSequence[ElemT]):
    """Base class for custom list-like data structures to define index-sets.

    Provides implementations for:
    1. Mutable sequence operations from `builtins.list`, while preventing duplicates.
    2. Rich comparison operations from `builtins.set`.

    Parameters
    ----------
    elems : list, optional
        Elements to be encapsulated in the IndexSet.

    Raises
    ------
    ValueError
        If any element in input is invalid.
    ValueError
        If the input includes duplicate elements.
    """

    # Private attributes
    # ------------------
    # _list : list
    #     List of elements for mutable sequence operations.
    # _set : set
    #     Set of elements for preventing duplicates, faster `in` lookup, and rich comparisons.

    __slots__ = ('_list', '_set')

    def __init__(self, elems: list[ElemT] | None = None) -> None:
        if elems is not None:
            if self._validate_elements(elems):
                self._set: set[ElemT] = self._ensure_no_duplicates(elems)
                self._list: list[ElemT] = elems
        else:
            self._set = set()
            """Set of elements for preventing duplicates, faster `in` lookup, and rich
            comparisons."""
            self._list = []
            """List of elements for mutable sequence operations."""

    def __repr__(self) -> str:
        # Printable string representation.
        return self._list.__repr__()

    def _ensure_no_duplicates(self, elems: list[ElemT]) -> set[ElemT]:
        """Ensure that a list of elements has no duplicates and coerce it to a set.

        Parameters
        ----------
        elems : list

        Returns
        -------
        set

        Raises
        ------
        ValueError
            If the list has duplicates.
        """
        unique = set(elems)
        if len(elems) > len(unique):
            raise ValueError(f'input introduced duplicates in {self.__class__.__name__}')
        return unique

    def _ensure_unique_element(self, elem: ElemT) -> None:
        """Raise ValueError if `elem` is already present in ``_set``.

        Parameters
        ----------
        elem : element

        Raises
        ------
        ValueError
            If the element is already present in the IndexSet.
        """
        if elem in self._set:
            raise ValueError(f'input introduced duplicates in {self.__class__.__name__}')

    def _add_unique_element(self, elem: ElemT) -> None:
        """Add a validated unique `elem` to ``_set``.

        Parameters
        ----------
        elem : element
        """
        self._set.add(elem)

    def _intersection_list(self, *others: Iterable[object]) -> list[ElemT]:
        """Return elements in ``self._list`` common to all ``others``, preserving order.

        Parameters
        ----------
        *others : iterable
            Iterables to intersect with.

        Returns
        -------
        list
            Elements present in both ``self`` and all ``others``, in ``self``'s order.
        """
        common = self._set.intersection(*others)
        return [x for x in self._list if x in common]

    def _difference_list(self, *others: Iterable[object]) -> list[ElemT]:
        """Return elements in ``self._list`` not in any ``others``, preserving order.

        Parameters
        ----------
        *others : iterable
            Iterables whose elements should be excluded.

        Returns
        -------
        list
            Remaining elements in ``self``'s order.
        """
        remaining = self._set.difference(*others)
        return [x for x in self._list if x in remaining]

    def _union_list(self, *others: Iterable[Any]) -> list[Any]:
        """Return unique elements from ``self._list`` followed by ``others``, preserving order.

        Parameters
        ----------
        *others : iterable
            Iterables whose elements should be appended if not already seen.

        Returns
        -------
        list
            Combined unique elements in first-seen order.
        """
        seen: dict[Any, None] = dict.fromkeys(self._list)
        for other in others:
            seen.update(dict.fromkeys(other))
        return list(seen)

    def _symmetric_difference_list(self, other: Iterable[Any]) -> list[Any]:
        """Return elements in either ``self`` or ``other`` but not both, preserving order.

        Parameters
        ----------
        other : iterable
            Iterable to take symmetric difference with.

        Returns
        -------
        list
            Elements from ``self._list`` not in ``other``, followed by elements from ``other``
            not in ``self``.
        """
        other_dict: dict[Any, None] = dict.fromkeys(other)
        return [x for x in self._list if x not in other_dict] + [
            x for x in other_dict if x not in self._set
        ]

    def _validate_elements(self, elems: list[ElemT]) -> bool:
        """Validate all elements of a list.

        Parameters
        ----------
        elems : list

        Returns
        -------
        bool
        """
        # Add specific checks in subclasses by overloading this method
        # No checks in the base class; so always return True
        return True  # pragma: no cover

    def _remove_elements(self, elems: list[ElemT]) -> None:
        """Remove elements from the IndexSet.

        Parameters
        ----------
        elems : list
        """
        self._set.difference_update(elems)

    def __eq__(self, other: object, /) -> bool:
        # Rich comparison `self == other` (equivalence), if other is also of the same type.
        if not isinstance(other, self.__class__):
            return NotImplemented
        return self._set == other._set

    def __ne__(self, other: object, /) -> bool:
        # Rich comparison `self != other` (non-equivalence), if other is also of the same type.
        if not isinstance(other, self.__class__):
            return NotImplemented
        return self._set != other._set

    def _concat_list(self, other: Iterable[Any]) -> list[Any]:
        """Validate and concatenate elements from another iterable onto ``self._list``.

        Parameters
        ----------
        other : iterable
            Elements to append.

        Returns
        -------
        list
            New list with the concatenated elements.

        Raises
        ------
        TypeError
            If `other` is not an iterable or contains invalid element types.
        ValueError
            If any element is invalid.
        """
        try:
            lst_other = list(other)
        except TypeError:
            raise TypeError(
                f'can only concatenate an iterable to {self.__class__.__name__}'
            ) from None
        if lst_other:
            self._validate_elements(lst_other)
            return self._list + lst_other
        return self._list.copy()

    def _extend_validated(self, new: list[ElemT]) -> None:
        """Validate and append a batch of elements in O(m) time.

        Parameters
        ----------
        new : list
            Elements to validate and append.
        """
        if new and self._validate_elements(new):
            if not self._set.isdisjoint(new):
                raise ValueError(f'input introduced duplicates in {self.__class__.__name__}')
            new_set = self._ensure_no_duplicates(new)
            self._set.update(new_set)
            self._list.extend(new)

    @override
    def __iadd__(self, other: Iterable[ElemT], /) -> Self:
        # Concatenate `self` with `other`, in-place.
        try:
            new = list(other)
        except TypeError:
            raise TypeError(
                f'can only concatenate an iterable to {self.__class__.__name__}'
            ) from None
        self._extend_validated(new)
        return self

    @overload
    def __getitem__(self, index: SupportsIndex, /) -> ElemT: ...  # numpydoc ignore=GL08

    @overload
    def __getitem__(self, index: slice, /) -> list[ElemT]: ...  # numpydoc ignore=GL08

    @override
    def __getitem__(self, index: SupportsIndex | slice, /) -> ElemT | list[ElemT]:
        # Get element(s) at particular position index or slice.
        try:
            return self._list[index]
        except IndexError:
            raise IndexError('position index out of range') from None
        except TypeError:
            raise TypeError(
                f'position indices must be integers or slices, not {type(index).__name__}'
            ) from None

    def _setitem_idx(self, index: SupportsIndex, elem: ElemT, /) -> None:
        # __setitem__ implementation for `index` input.
        lst_elem = [elem]
        if self._validate_elements(lst_elem):
            try:
                old: ElemT = self._list[index]  # access old elem at given position index
            except IndexError:
                raise IndexError('position index out of range') from None
            if elem in self._set and elem != old:
                raise ValueError(f'input introduced duplicates in {self.__class__.__name__}')
            self._list[index] = elem
            self._set.discard(old)
            self._add_unique_element(elem)

    def _setitem_slice(self, index: slice, elem: Iterable[ElemT], /) -> None:
        # __setitem__ implementation for `slice` input.
        try:
            lst_elem = list(elem)
        except TypeError:
            raise TypeError('can only assign an iterable') from None
        if not lst_elem or self._validate_elements(lst_elem):
            updated = self._list.copy()
            updated[index] = lst_elem
            if updated:
                self._set = self._ensure_no_duplicates(updated)
                self._list = updated
            else:
                self.clear()

    @override
    def __setitem__(self, index: SupportsIndex | slice, elem: ElemT | Iterable[ElemT], /) -> None:
        # Assign element(s) at particular position index or slice.
        match index:
            case SupportsIndex():
                self._setitem_idx(index, cast('ElemT', elem))
            case slice():
                self._setitem_slice(index, cast('Iterable[ElemT]', elem))
            case _:
                raise TypeError(
                    f'position indices must be integers or slices, not {type(index).__name__}'
                )

    @override
    def __delitem__(self, index: SupportsIndex | slice, /) -> None:
        # Remove element(s) at particular position index or slice.
        try:
            match index:
                case SupportsIndex():
                    old = [self._list[index]]  # save old element
                case slice():
                    old = self._list[index]  # save old elements
                case _:
                    raise TypeError(
                        f'position indices must be integers or slices, not {type(index).__name__}'
                    )
            del self._list[index]
            self._remove_elements(old)
        except IndexError:
            raise IndexError('position index out of range') from None

    @override
    def __contains__(self, elem: object, /) -> bool:
        # Set membership test: `element in self`.
        return self._set.__contains__(elem)

    @override
    def __iter__(self) -> Iterator[ElemT]:
        # Iterate over `self`.
        return iter(self._list)

    @override
    def __reversed__(self) -> Iterator[ElemT]:
        # Iterate over `self` in reverse.
        return reversed(self._list)

    @override
    def __len__(self) -> int:
        # Get the length of `self`.
        return len(self._list)

    @override
    def count(self, value: object, /) -> int:
        """Return the number of occurrences of a value in the IndexSet (0 or 1).

        Parameters
        ----------
        value : object

        Returns
        -------
        int
        """
        return int(value in self._set)

    @override
    def index(
        self, elem: ElemT, start: SupportsIndex = 0, end: SupportsIndex = sys.maxsize, /
    ) -> int:
        """Get the position index of an element in the IndexSet.

        Parameters
        ----------
        elem : element
        start : int, default ``0`` (beginning of the IndexSet)
            Start searching from this index.
        end : int, default ``sys.maxsize`` (effectively, end of the IndexSet)
            Search up to this index.

        Returns
        -------
        int

        Raises
        ------
        ValueError
            If the element is not found.
        """
        if elem not in self._set:
            raise ValueError(f'`{elem}` not in {self.__class__.__name__}')
        try:
            return self._list.index(elem, start, end)
        except ValueError:
            raise ValueError(f'`{elem}` not in {self.__class__.__name__}') from None

    @override
    def append(self, elem: ElemT, /) -> None:
        """Append an element to the end of the IndexSet, in-place.

        Parameters
        ----------
        elem : element

        Raises
        ------
        TypeError
            If the element has an invalid type.
        ValueError
            If the element is invalid.
        ValueError
            If the element is already present in the IndexSet (introduces a duplicate).
        """
        new = [elem]
        if self._validate_elements(new):
            self._ensure_unique_element(elem)
            self._add_unique_element(elem)
            self._list.append(elem)

    @override
    def extend(self, elems: Iterable[ElemT], /) -> None:
        """Extend the IndexSet by appending elements from an iterable, in-place.

        Parameters
        ----------
        elems : iterable

        Raises
        ------
        TypeError
            If `elems` is not an iterable or any element has an invalid type.
        ValueError
            If any element is invalid.
        ValueError
            If any element is already present in the IndexSet (introduces duplicate(s)).
        """
        try:
            new = list(elems)
        except TypeError:
            raise TypeError(f'can only extend {self.__class__.__name__} with an iterable') from None
        self._extend_validated(new)

    @override
    def insert(self, index: SupportsIndex, elem: ElemT, /) -> None:
        """Insert an element at a position index in the IndexSet.

        Parameters
        ----------
        index : int
        elem : element

        Raises
        ------
        TypeError
            If `index` is not an integer or `elem` has an invalid type.
        ValueError
            If the element is invalid.
        ValueError
            If the element is already present in the IndexSet (introduces a duplicate).
        """
        match index:
            case SupportsIndex():
                elems = [elem]
                if self._validate_elements(elems):
                    self._ensure_unique_element(elem)
                    self._list.insert(index, elem)
                    self._add_unique_element(elem)
            case _:
                raise TypeError(f'position index must be an integer, not {type(index).__name__}')

    @override
    def remove(self, elem: ElemT, /) -> None:
        """Remove an element from the IndexSet, in-place.

        Parameters
        ----------
        elem : element

        Raises
        ------
        ValueError
            If the element is not present in the IndexSet.
        """
        if elem not in self._set:
            raise ValueError(f'`{elem}` not in {self.__class__.__name__}')
        self._list.remove(elem)
        self._remove_elements([elem])

    @override
    def pop(self, index: SupportsIndex = -1, /) -> ElemT:
        """Remove and return the element at a position index in the IndexSet.

        Parameters
        ----------
        index : int, default ``-1`` (last element)

        Returns
        -------
        element

        Raises
        ------
        IndexError
            If the IndexSet is empty.
        IndexError
            If position index is out of range.
        """
        # Don't need to override the error message from list class
        elem = self._list.pop(index)
        self._remove_elements([elem])
        return elem

    @override
    def clear(self) -> None:
        """Remove all elements from the IndexSet."""
        if self._list:  # is pouplated
            self._list.clear()
            self._set.clear()

    def sort(
        self,
        *,
        key: Callable[[ElemT], SupportsRichComparison] | None = None,
        reverse: bool = False,
    ) -> None:
        """Sort the IndexSet in ascending order, in-place.

        Parameters
        ----------
        key : function, optional
            Function to be applied to each element to get comparison keys for sorting order, by
            default ``None``.
        reverse : bool, default ``False``
            Whether to sort in descending order.

        Raises
        ------
        TypeError
            When the IndexSet has non-comparable elements i.e., heterogeneous data types like `int`
            and `str` within the same IndexSet.
        """
        self._sort_impl(key=key, reverse=reverse)

    def _sort_impl(
        self,
        *,
        key: Callable[[ElemT], SupportsRichComparison] | None = None,
        reverse: bool = False,
    ) -> None:
        """Sort the internal element list in place.

        Parameters
        ----------
        key : function, optional
            Key extraction function passed to ``list.sort``.
        reverse : bool, default ``False``
            Whether to sort in descending order.

        Raises
        ------
        TypeError
            When the IndexSet has non-comparable elements i.e., heterogeneous data types like `int`
            and `str` within the same IndexSet.
        """
        if key is None:
            cast('list[SupportsRichComparison]', self._list).sort(reverse=reverse)
        else:
            self._list.sort(key=key, reverse=reverse)

    @override
    def reverse(self) -> None:
        """Reverse the order of elements of the IndexSet, in-place."""
        self._list.reverse()

    def isdisjoint(self, other: Iterable[object]) -> bool:
        """Whether the IndexSet has no elements in common with another iterable, or not.

        Parameters
        ----------
        other : iterable

        Returns
        -------
        bool
        """
        return self._set.isdisjoint(other)


class IndexSet1D(IndexSetBase[Elem1DT]):
    """Custom list-like data structure to define index-sets with 1-dim scalar elements.

    Requires all elements to be unique scalars (such as `int`, `str`, `Timestamp`, etc.).
    Supports all mutable sequence operations from `builtins.list` and rich comparisons from
    `builtins.set`.

    Parameters
    ----------
    iterable : iterable, optional
        Input data to be encapsulated in the IndexSet.
    name : str, optional
        Name to refer to 1-dim scalar elements - not used internally, and solely for user
        reference.

    Raises
    ------
    TypeError
        If `iterable` is not iterable.
    TypeError
        If the input contains non-scalar element(s) (any iterable except string).
    TypeError
        If `name` is not a string.
    ValueError
        If the input includes duplicate elements.

    See Also
    --------
    IndexSetND : For N-dim tuple elements.

    Examples
    --------
    Constructing empty to populate later:

    >>> IndexSet1D()
    IndexSet1D:
    []

    Constructing with an iterable:

    >>> IndexSet1D(range(3))
    IndexSet1D:
    [0, 1, 2]

    >>> IndexSet1D(['Delhi', 'Seattle', 'Tokyo'], name='CITY')
    IndexSet1D: (CITY)
    ['Delhi', 'Seattle', 'Tokyo']
    """

    # Private attributes
    # ------------------
    # _list : list
    #     List of elements for mutable sequence operations.
    # _set : set
    #     Set of elements for identifying duplicates, faster `in` lookup, and rich comparisons.

    __slots__ = ('_name',)

    def __init__(
        self, iterable: Iterable[Elem1DT] | None = None, /, *, name: str | None = None
    ) -> None:
        self.name = name

        if iterable is not None:
            try:
                elems = list(iterable)
            except TypeError:
                raise TypeError(f'{self.__class__.__name__} expected an iterable input') from None

            super().__init__(elems)

        else:
            super().__init__(None)

    @property
    def name(self) -> str | None:
        """Name to refer to 1-dim scalar elements.

        Not used internally, and solely for user reference.

        Returns
        -------
        str or None
        """
        return self._name

    @name.setter
    def name(self, value: str | None) -> None:
        match value:
            case None | str():
                self._name = value
            case _:
                raise TypeError('`name` should be a string')

    def _get_repr_header(self) -> str:
        # Header for repr.
        if self.name is not None:
            return f'{self.__class__.__name__}: ({self.name})'
        else:
            return f'{self.__class__.__name__}:'

    def __repr__(self) -> str:
        # Printable string representation.
        return f'{self._get_repr_header()}\n{self._list.__repr__()}'

    def _repr_pretty_(self, p: MinimalRepresentationPrinter, cycle: bool) -> None:
        # Pretty repr for IPython.
        # https://ipython.readthedocs.io/en/stable/api/generated/IPython.lib.pretty.html#extending
        p.text(f'{self._get_repr_header()}\n')
        p.pretty(self._list)

    @classmethod
    def from_series(
        cls,
        series: pd.Series[Any],
        *,
        name: str | None = None,
    ) -> IndexSet1D[Any]:
        """Create an IndexSet1D from a pandas Series.

        Parameters
        ----------
        series : Series
            Input pandas Series whose values form the IndexSet1D.
        name : str, optional
            Name for the IndexSet. If not provided, defaults to the Series' `name` attribute
            (as str) if set, or None.

        Returns
        -------
        IndexSet1D

        Raises
        ------
        ValueError
            If the Series contains duplicate values.
        TypeError
            If the Series contains non-scalar values (any iterable except string).

        See Also
        --------
        IndexSet1D.from_dataframe : Create an IndexSet1D from a pandas DataFrame column.
        IndexSet1D.from_index : Create an IndexSet1D from a pandas Index.
        IndexSetND.from_dataframe : Create an IndexSetND from a pandas DataFrame.
        IndexSetND.from_index : Create an IndexSetND from a pandas MultiIndex.

        Examples
        --------
        >>> import pandas as pd
        >>> from opti_extensions import IndexSet1D
        >>> s = pd.Series(['Delhi', 'Seattle', 'Tokyo'], name='CITY')
        >>> IndexSet1D.from_series(s)
        IndexSet1D: (CITY)
        ['Delhi', 'Seattle', 'Tokyo']
        >>> IndexSet1D.from_series(s, name='CUSTOM')
        IndexSet1D: (CUSTOM)
        ['Delhi', 'Seattle', 'Tokyo']
        """
        if name is None and series.name is not None:
            name = str(series.name)
        return IndexSet1D(series, name=name)

    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        column: str,
        name: str | None = None,
    ) -> IndexSet1D[Any]:
        """Create an IndexSet1D from a column of a pandas DataFrame.

        Parameters
        ----------
        df : DataFrame
            Input pandas DataFrame.
        column : str
            Name of the column whose values form the IndexSet1D.
        name : str, optional
            Name for the IndexSet. If not provided, defaults to `column`.

        Returns
        -------
        IndexSet1D

        Raises
        ------
        KeyError
            If `column` is not found in DataFrame columns.
        ValueError
            If the column contains duplicate values.
        TypeError
            If the column contains non-scalar values (any iterable except string).

        See Also
        --------
        IndexSet1D.from_series : Create an IndexSet1D from a pandas Series.
        IndexSet1D.from_index : Create an IndexSet1D from a pandas Index.
        IndexSetND.from_dataframe : Create an IndexSetND from a pandas DataFrame.

        Examples
        --------
        >>> import pandas as pd
        >>> from opti_extensions import IndexSet1D
        >>> df = pd.DataFrame({'CITY': ['Delhi', 'Seattle', 'Tokyo'], 'POP': [32, 4, 37]})
        >>> IndexSet1D.from_dataframe(df, column='CITY')
        IndexSet1D: (CITY)
        ['Delhi', 'Seattle', 'Tokyo']
        >>> IndexSet1D.from_dataframe(df, column='CITY', name='CUSTOM')
        IndexSet1D: (CUSTOM)
        ['Delhi', 'Seattle', 'Tokyo']
        """
        s = df[column]
        return cls.from_series(s, name=name if name is not None else column)

    @classmethod
    def from_index(
        cls,
        index: pd.Index[Any],
        *,
        name: str | None = None,
    ) -> IndexSet1D[Any]:
        """Create an IndexSet1D from a pandas Index.

        Parameters
        ----------
        index : Index
            Input pandas single-level Index whose values form the IndexSet1D.
        name : str, optional
            Name for the IndexSet. If not provided, defaults to the Index's `name` attribute
            (as str) if set, or None.

        Returns
        -------
        IndexSet1D

        Raises
        ------
        ValueError
            If the Index contains duplicate values.
        TypeError
            If the Index has non-scalar values (any iterable except string) or is a MultiIndex.

        See Also
        --------
        IndexSet1D.from_dataframe : Create an IndexSet1D from a pandas DataFrame column.
        IndexSet1D.from_series : Create an IndexSet1D from a pandas Series.
        IndexSetND.from_dataframe : Create an IndexSetND from a pandas DataFrame.
        IndexSetND.from_index : Create an IndexSetND from a pandas MultiIndex.

        Examples
        --------
        >>> import pandas as pd
        >>> from opti_extensions import IndexSet1D
        >>> idx = pd.Index(['WH-A', 'WH-B', 'WH-C'], name='WAREHOUSE')
        >>> IndexSet1D.from_index(idx)
        IndexSet1D: (WAREHOUSE)
        ['WH-A', 'WH-B', 'WH-C']
        >>> IndexSet1D.from_index(idx, name='CUSTOM')
        IndexSet1D: (CUSTOM)
        ['WH-A', 'WH-B', 'WH-C']
        """
        if getattr(index, 'nlevels', 1) > 1:
            raise TypeError('MultiIndex is not supported by IndexSet1D; use IndexSetND.from_index')
        if name is None and index.name is not None:
            name = str(index.name)
        return IndexSet1D(index, name=name)

    @staticmethod
    def _from_validated(
        elems: list[Elem1DU],
        elem_set: set[Elem1DU],
        *,
        name: str | None = None,
    ) -> IndexSet1D[Elem1DU]:
        """Construct an IndexSet1D directly from pre-validated data.

        Parameters
        ----------
        elems : list
            Validated list of unique scalar elements.
        elem_set : set
            Set matching `elems`.
        name : str, optional
            Optional dimension name.

        Returns
        -------
        IndexSet1D
        """
        obj = cast('IndexSet1D[Elem1DU]', object.__new__(IndexSet1D))
        obj.name = name
        obj._list = elems
        obj._set = elem_set
        return obj

    def copy(self) -> IndexSet1D[Elem1DT]:
        """Return a shallow copy of the IndexSet1D.

        Returns
        -------
        IndexSet1D
        """
        return IndexSet1D._from_validated(self._list.copy(), self._set.copy(), name=self._name)

    def __copy__(self) -> IndexSet1D[Elem1DT]:
        return self.copy()

    @staticmethod
    def _check_allscalars(elems: list[Any]) -> None:
        """Check if a list contains all 1-dim scalar elements (no iterables except string).

        Parameters
        ----------
        elems : list

        Raises
        ------
        TypeError
            If the list contains non-scalar element(s) (any iterable except string).
        """
        _check_all_scalars(elems, noun='element')

    @override
    def _validate_elements(self, elems: list[Elem1DT]) -> bool:
        """Validate all elements of a list.

        Validation includes the following checks:
        * If all elements are 1-dim scalars (no iterables except string).

        Parameters
        ----------
        elems : list

        Returns
        -------
        bool

        Raises
        ------
        TypeError
            If the list contains non-scalar element(s) (any iterable except string).
        """
        self._check_allscalars(elems)
        return True

    def __lt__(self, other: IndexSet1D[Elem1DU], /) -> bool:
        # Rich comparison `self < other` (proper subset), if other is also of the same type.
        if not isinstance(other, IndexSet1D):
            return NotImplemented
        return self._set < other._set

    def __le__(self, other: IndexSet1D[Elem1DU], /) -> bool:
        # Rich comparison `self <= other` (subset), if other is also of the same type.
        if not isinstance(other, IndexSet1D):
            return NotImplemented
        return self._set <= other._set

    def __gt__(self, other: IndexSet1D[Elem1DU], /) -> bool:
        # Rich comparison `self > other` (proper superset), if other is also of the same type.
        if not isinstance(other, IndexSet1D):
            return NotImplemented
        return self._set > other._set

    def __ge__(self, other: IndexSet1D[Elem1DU], /) -> bool:
        # Rich comparison `self >= other` (superset), if other is also of the same type.
        if not isinstance(other, IndexSet1D):
            return NotImplemented
        return self._set >= other._set

    def __add__(self, other: Iterable[Elem1DU], /) -> IndexSet1D[Elem1DT | Elem1DU]:
        # Concatenate `self` with `other` and return a new instance.
        return IndexSet1D(self._concat_list(other), name=self.name)

    def intersection(self, *others: Iterable[object]) -> IndexSet1D[Elem1DT]:
        """Return a new IndexSet1D with elements common to the IndexSet1D and all others.

        The new IndexSet1D will have the same `name` attribute as the original.

        Parameters
        ----------
        *others : iterable

        Returns
        -------
        IndexSet1D
        """
        elems = self._intersection_list(*others)
        return IndexSet1D._from_validated(elems, set(elems), name=self._name)

    def union(self, *others: Iterable[Elem1DU]) -> IndexSet1D[Elem1DT | Elem1DU]:
        """Return a new IndexSet1D with elements from the IndexSet1D and all others.

        The new IndexSet1D will have the same `name` attribute as the original.

        Parameters
        ----------
        *others : iterable

        Returns
        -------
        IndexSet1D

        Raises
        ------
        TypeError
            If any input in `others` is not iterable or introduces non-scalar element(s) (any
            iterable except string).
        """
        return IndexSet1D(self._union_list(*others), name=self.name)

    def difference(self, *others: Iterable[object]) -> IndexSet1D[Elem1DT]:
        """Return a new IndexSet1D with elements in the IndexSet1D that are not in the others.

        The new IndexSet1D will have the same `name` attribute as the original.

        Parameters
        ----------
        *others : iterable

        Returns
        -------
        IndexSet1D
        """
        elems = self._difference_list(*others)
        return IndexSet1D._from_validated(elems, set(elems), name=self._name)

    def symmetric_difference(self, other: Iterable[Elem1DU]) -> IndexSet1D[Elem1DT | Elem1DU]:
        """Return a new IndexSet1D with elements in either the IndexSet1D or other but not both.

        The new IndexSet1D will have the same `name` attribute as the original.

        Parameters
        ----------
        other : iterable

        Returns
        -------
        IndexSet1D

        Raises
        ------
        TypeError
            If `other` is not iterable or introduces non-scalar element(s) (any iterable except
            string).
        """
        return IndexSet1D(self._symmetric_difference_list(other), name=self.name)

    def __and__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT]:
        # Set operation `self & other` (intersection), if other is also of the same type.
        # Returns a new instance with the same `name` attribute.
        if not isinstance(other, IndexSet1D):
            return NotImplemented
        elems = self._intersection_list(other._set)
        return IndexSet1D._from_validated(elems, set(elems), name=self._name)

    def __iand__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT]:
        # In-place set operation `self &= other` (intersection), if other is also of the same type.
        if not isinstance(other, IndexSet1D):
            return NotImplemented

        self._list = self._intersection_list(other._set)
        self._set &= other._set

        return self

    def __or__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT | Elem1DU]:
        # Set operation `self | other` (union), if other is also of the same type.
        # Returns a new instance with the same `name` attribute.
        if not isinstance(other, IndexSet1D):
            return NotImplemented
        elems: list[Elem1DT | Elem1DU] = [
            *self._list,
            *(x for x in other._list if x not in self._set),
        ]
        return IndexSet1D._from_validated(elems, self._set | other._set, name=self._name)

    # mypy rejects invariant __ior__ when __or__ has a widening Elem1DU overload
    def __ior__(self, other: IndexSet1D[Elem1DT]) -> IndexSet1D[Elem1DT]:  # type: ignore[misc]
        # In-place set operation `self |= other` (union), if other is also of the same type.
        if not isinstance(other, IndexSet1D):
            return NotImplemented

        self._list.extend(x for x in other._list if x not in self._set)
        self._set |= other._set

        return self

    def __sub__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT]:
        # Set operation `self - other` (difference), if other is also of the same type.
        # Returns a new instance with the same `name` attribute.
        if not isinstance(other, IndexSet1D):
            return NotImplemented
        elems = [x for x in self._list if x not in other._set]
        return IndexSet1D._from_validated(elems, self._set - other._set, name=self._name)

    def __isub__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT]:
        # In-place set operation `self -= other` (difference), if other is also of the same type.
        if not isinstance(other, IndexSet1D):
            return NotImplemented

        self._list = [x for x in self._list if x not in other._set]
        self._set -= other._set

        return self

    def __xor__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT | Elem1DU]:
        # Set operation `self ^ other` (symmetric difference), if other is also of the same type.
        # Returns a new instance with the same `name` attribute.
        if not isinstance(other, IndexSet1D):
            return NotImplemented
        elems: list[Elem1DT | Elem1DU] = [
            *(x for x in self._list if x not in other._set),
            *(x for x in other._list if x not in self._set),
        ]
        return IndexSet1D._from_validated(elems, self._set ^ other._set, name=self._name)

    # mypy rejects invariant __ixor__ when __xor__ has a widening Elem1DU overload
    def __ixor__(self, other: IndexSet1D[Elem1DT]) -> IndexSet1D[Elem1DT]:  # type: ignore[misc]
        # In-place set operation `self ^= other` (sym diff), if other is also of the same type.
        if not isinstance(other, IndexSet1D):
            return NotImplemented

        self._list = [x for x in self._list if x not in other._set] + [
            x for x in other._list if x not in self._set
        ]
        self._set ^= other._set

        return self

    @override
    def sort(
        self,
        *,
        key: Callable[[Elem1DT], SupportsRichComparison] | None = None,
        reverse: bool = False,
    ) -> None:
        """Sort the IndexSet in ascending order, in-place.

        Parameters
        ----------
        key : function, optional
            Function to be applied to each element to get comparison keys for sorting order, by
            default ``None``.
        reverse : bool, default ``False``
            Whether to sort in descending order.

        Raises
        ------
        TypeError
            When the IndexSet has non-comparable elements i.e., heterogeneous data types like `int`
            and `str` within the same IndexSet.
        """
        super()._sort_impl(key=key, reverse=reverse)


class IndexSetND(IndexSetBase[ElemNDT]):
    """Custom list-like data structure to define index-sets with N-dim tuple elements.

    Requires all elements to be unique tuples of the same length, each containing 'N' scalars (such
    as `int`, `str`, `Timestamp`, etc.). Supports all mutable sequence operations from
    `builtins.list` and rich comparisons from `builtins.set`. Allows efficient selection of subsets
    using wildcard patterns with the `subset` method and position indices with the `squeeze` method.

    Parameters
    ----------
    *iterables : iterable, optional
        Input data to be encapsulated in the IndexSet, in one of the following forms:

        * An iterable of unique tuples of the same length, each containing 'N' scalars.
        * An iterable of unique tuple-like containers of the same length, each containing 'N'
          scalars - will be coerced to tuples.
        * An arbitrary number of iterables of scalars or K-dim tuple-like containers or a mix of
          both - will enumerate all possible combinations and construct tuples composed of 'N'
          scalars.

        See examples below.

    names : sequence of str, optional
        Names to refer to each dimension of N-dim tuple elements - not used internally, and solely
        for user reference.

    Raises
    ------
    TypeError
        If any input in `iterables` is not iterable.
    TypeError
        If input includes (or creates) non-tuple element(s).
    TypeError
        If input includes (or creates) tuple element(s) containing non-scalar value(s) (any
        iterable except string).
    TypeError
        If `names` is not a sequence of strings.
    ValueError
        If input includes (or creates) tuple elements of different lengths.
    ValueError
        If input includes (or creates) tuple elements of length less than 2.
    ValueError
        If input includes (or creates) duplicate elements.

    See Also
    --------
    IndexSet1D : For 1-dim scalar elements.

    Examples
    --------
    Constructing empty to populate later:

    >>> IndexSetND()
    IndexSetND:
    []

    Constructing with a list of tuples:

    >>> IndexSetND(
    ...     [('chair', 0), ('chair', 1), ('chair', 2), ('desk', 0), ('desk', 1), ('desk', 2)],
    ...     names=['PRODUCT', 'PERIOD'],
    ... )
    IndexSetND: (PRODUCT, PERIOD)
    [('chair', 0), ('chair', 1), ('chair', 2), ('desk', 0), ('desk', 1), ('desk', 2)]

    Constructing with an arbitrary number of iterables to enumerate all possible combinations:

    >>> IndexSetND(range(2), range(2), range(2))
    IndexSetND:
    [(0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (1, 0, 0), (1, 0, 1), (1, 1, 0), (1, 1, 1)]

    >>> IndexSetND(['chair', 'desk'], range(3), names=['PRODUCT', 'PERIOD'])
    IndexSetND: (PRODUCT, PERIOD)
    [('chair', 0), ('chair', 1), ('chair', 2), ('desk', 0), ('desk', 1), ('desk', 2)]

    >>> IndexSetND(
    ...     [('chair', 'WH-A'), ('chair', 'WH-B'), ('desk', 'WH-B')],
    ...     range(2),
    ...     names=['PRODUCT', 'WAREHOUSE', 'PERIOD'],
    ... )
    IndexSetND: (PRODUCT, WAREHOUSE, PERIOD)
    [('chair', 'WH-A', 0),
     ('chair', 'WH-A', 1),
     ('chair', 'WH-B', 0),
     ('chair', 'WH-B', 1),
     ('desk', 'WH-B', 0),
     ('desk', 'WH-B', 1)]
    """

    # Private attributes
    # ------------------
    # _list : list
    #     List of elements for mutable sequence operations.
    # _set : set
    #     Set of elements for identifying duplicates, faster `in` lookup, and rich comparisons.
    # _tuplelen : int
    #     Length of each tuple element.
    # _index_groups : dict[tuple, defaultdict[tuple, list]]
    #     Cache of index groups for efficient `subset` and `squeeze` operations.
    #     * Keys:   Unique combinations of tuple element values at given dimension indices.
    #     * Values: Tuple elements corresponding to the combination, if any (or an empty list
    #               otherwise).

    __slots__ = ('_names', '_tuplelen', '_index_groups')

    def __init__(
        self,
        *iterables: Iterable[Any],
        names: SequenceNotStr[str] | None = None,
    ) -> None:
        self._names: list[str] | None = None
        self.names = names

        self._index_groups: dict[tuple[int, ...], IndexGroup[ElemNDT]] = {}
        """Cache of index groups for efficient `subset` and `squeeze` operations."""

        self._tuplelen: int | None = None
        """Length of each tuple element, or None when empty."""

        if iterables:  # is populated
            type_error_msg = f'{self.__class__.__name__} expected iterable input(s)'
            elems: list[Any]

            if len(iterables) > 1:
                try:
                    elems = list(product(*iterables))
                except TypeError:
                    raise TypeError(type_error_msg) from None

                if elems:  # is populated
                    # if product combinations are nested iterables, flatten to tuple elements
                    if any(
                        isinstance(i, Iterable) and not isinstance(i, str)
                        for elem in elems
                        for i in elem
                    ):
                        elems = [tuple(self._flatten(x)) for x in elems]

            else:
                try:
                    elems = list(*iterables)
                except TypeError:
                    raise TypeError(type_error_msg) from None

                # if elements are non-tuple sequences (excl. str/bytes-like), coerce to tuples
                if elems and all(
                    isinstance(elem, Sequence)
                    and not isinstance(elem, (tuple, *_NON_SEQ_BYTES_STR_TYPES))
                    for elem in elems
                ):
                    elems = [tuple(elem) for elem in elems]

            if elems:  # is populated
                super().__init__(cast('list[ElemNDT]', elems))
            else:
                super().__init__(None)

        else:
            super().__init__(None)

    @property
    def names(self) -> Sequence[str] | None:
        """Names to refer to each dimension of N-dim tuple elements.

        Not used internally, and solely for user reference.

        Returns
        -------
        sequence of str or None
        """
        return self._names.copy() if self._names is not None else None

    @names.setter
    def names(self, value: SequenceNotStr[str] | None) -> None:
        self._names = _validate_str_sequence(value, 'names')

    def _get_repr_header(self) -> str:
        # Header for repr.
        if self.names is not None:
            return f'{self.__class__.__name__}: ({", ".join(self.names)})'
        else:
            return f'{self.__class__.__name__}:'

    def __repr__(self) -> str:
        # Printable string representation.
        return f'{self._get_repr_header()}\n{self._list.__repr__()}'

    def _repr_pretty_(self, p: MinimalRepresentationPrinter, cycle: bool) -> None:
        # Pretty repr for IPython.
        # https://ipython.readthedocs.io/en/stable/api/generated/IPython.lib.pretty.html#extending
        p.text(f'{self._get_repr_header()}\n')
        p.pretty(self._list)

    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        columns: SequenceNotStr[str] | None = None,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, ...]]:
        """Create an IndexSetND from a pandas DataFrame.

        Parameters
        ----------
        df : DataFrame
            Input pandas DataFrame whose rows form the tuple elements of the IndexSetND.
        columns : sequence of str, optional
            Subset of DataFrame columns to use. If not specified, all columns are used.
        names : sequence of str, optional
            Dimension names for the IndexSetND. If not specified, defaults to the DataFrame's
            column names (as strings).

        Returns
        -------
        IndexSetND

        Raises
        ------
        ValueError
            If `columns` is empty.
        ValueError
            If the DataFrame or `columns` has fewer than two columns.
        ValueError
            If the DataFrame rows contain duplicates.
        KeyError
            If any column in `columns` is not found in DataFrame columns.
        TypeError
            If the DataFrame contains non-scalar values (any iterable except string).

        See Also
        --------
        IndexSetND.from_index : Create an IndexSetND from a pandas MultiIndex.
        IndexSet1D.from_dataframe : Create an IndexSet1D from a pandas DataFrame column.
        IndexSet1D.from_series : Create an IndexSet1D from a pandas Series.
        IndexSet1D.from_index : Create an IndexSet1D from a pandas Index.

        Examples
        --------
        >>> import pandas as pd
        >>> from opti_extensions import IndexSetND
        >>> df = pd.DataFrame(
        ...     {
        ...         'PRODUCT': ['chair', 'chair', 'desk', 'desk'],
        ...         'WAREHOUSE': ['WH-A', 'WH-B', 'WH-B', 'WH-C'],
        ...         'PERIOD': [0, 1, 0, 1],
        ...     }
        ... )
        >>> IndexSetND.from_dataframe(df)
        IndexSetND: (PRODUCT, WAREHOUSE, PERIOD)
        [('chair', 'WH-A', 0),
         ('chair', 'WH-B', 1),
         ('desk', 'WH-B', 0),
         ('desk', 'WH-C', 1)]
        >>> IndexSetND.from_dataframe(df, columns=('PRODUCT', 'PERIOD'), names=['P', 'T'])
        IndexSetND: (P, T)
        [('chair', 0),
         ('chair', 1),
         ('desk', 0),
         ('desk', 1)]
        """
        if columns is not None:
            cols = list(columns)
            if not cols:
                raise ValueError('`columns` cannot be empty')
            df = df[cols]
        if len(df.columns) < 2:
            raise ValueError(
                'tuple elements must have length >= 2; use IndexSet1D for 1-dim elements'
            )
        if not df.empty:
            vals_to_check = (
                df.select_dtypes(exclude=['number', 'datetime', 'datetimetz', 'timedelta'])
                .to_numpy()
                .flat
            )
            if any(isinstance(i, Iterable) and not isinstance(i, str) for i in vals_to_check):
                raise TypeError('DataFrame has non-scalar value(s) (no iterables except string)')
        if names is None:
            import pandas as pd

            def _is_na(val: Any) -> bool:
                if _is_tuple(val):
                    return any(_is_na(item) for item in val)
                return pd.Series([val], dtype=object).isna().tolist()[0]

            names = None if any(_is_na(x) for x in df.columns) else list(map(str, df.columns))
        if df.empty:
            return IndexSetND._from_validated([], set(), names=names)
        elems: list[tuple[Hashable, ...]] = list(df.itertuples(index=False, name=None))
        elem_set = set(elems)
        if len(elem_set) < len(elems):
            raise ValueError('input introduced duplicates in IndexSetND')
        return IndexSetND._from_validated(elems, elem_set, names=names, tuplelen=len(df.columns))

    @classmethod
    def from_index(
        cls,
        index: pd.MultiIndex,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, ...]]:
        """Create an IndexSetND from a pandas MultiIndex.

        Parameters
        ----------
        index : MultiIndex
            Input pandas MultiIndex whose tuples form the elements of the IndexSetND.
        names : sequence of str, optional
            Dimension names for the IndexSetND. If not specified, defaults to the MultiIndex's
            level names (as strings).

        Returns
        -------
        IndexSetND

        Raises
        ------
        ValueError
            If the MultiIndex contains duplicate tuple elements.
        TypeError
            If the index is not a MultiIndex (single-level Index).
        TypeError
            If the MultiIndex contains non-scalar values (any iterable except string).

        See Also
        --------
        IndexSetND.from_dataframe : Create an IndexSetND from a pandas DataFrame.
        IndexSet1D.from_dataframe : Create an IndexSet1D from a pandas DataFrame column.
        IndexSet1D.from_index : Create an IndexSet1D from a pandas Index.
        IndexSet1D.from_series : Create an IndexSet1D from a pandas Series.

        Examples
        --------
        >>> import pandas as pd
        >>> from opti_extensions import IndexSetND
        >>> mi = pd.MultiIndex.from_tuples(
        ...     [('EAST', 'WH-A'), ('EAST', 'WH-B'), ('WEST', 'WH-C')],
        ...     names=('ZONE', 'WAREHOUSE'),
        ... )
        >>> IndexSetND.from_index(mi)
        IndexSetND: (ZONE, WAREHOUSE)
        [('EAST', 'WH-A'), ('EAST', 'WH-B'), ('WEST', 'WH-C')]
        >>> IndexSetND.from_index(mi, names=['Z', 'W'])
        IndexSetND: (Z, W)
        [('EAST', 'WH-A'), ('EAST', 'WH-B'), ('WEST', 'WH-C')]
        """
        if getattr(index, 'nlevels', 1) <= 1:
            raise TypeError(
                'Single-level Index is not supported by IndexSetND; use IndexSet1D.from_index'
            )
        if names is None:
            names = None if any(x is None for x in index.names) else list(map(str, index.names))
        return IndexSetND(index, names=names)

    @staticmethod
    def _from_validated(
        elems: list[ElemNDU],
        elem_set: set[ElemNDU],
        *,
        names: SequenceNotStr[str] | None = None,
        tuplelen: int | None = None,
    ) -> IndexSetND[ElemNDU]:
        """Construct an IndexSetND directly from pre-validated data.

        Parameters
        ----------
        elems : list
            Validated list of unique uniform N-dim tuple elements.
        elem_set : set
            Set matching `elems`.
        names : sequence of str, optional
            Optional dimension names.
        tuplelen : int, optional
            Arity of tuple elements, inferred from `elems` if populated.

        Returns
        -------
        IndexSetND
        """
        obj = cast('IndexSetND[ElemNDU]', object.__new__(IndexSetND))
        obj._names = _validate_str_sequence(names, 'names') if names is not None else None
        obj._list = elems
        obj._set = elem_set
        obj._index_groups = {}
        obj._tuplelen = len(elems[0]) if tuplelen is None and elems else tuplelen
        return obj

    def copy(self) -> IndexSetND[ElemNDT]:
        """Return a shallow copy of the IndexSetND.

        Returns
        -------
        IndexSetND
        """
        return IndexSetND._from_validated(
            self._list.copy(),
            self._set.copy(),
            names=self._names,
            tuplelen=self._tuplelen,
        )

    def __copy__(self) -> IndexSetND[ElemNDT]:
        return self.copy()

    def __getstate__(self) -> tuple[list[ElemNDT], set[ElemNDT], list[str] | None, int | None]:
        return (self._list, self._set, self._names, self._tuplelen)

    def __setstate__(
        self, state: tuple[list[ElemNDT], set[ElemNDT], list[str] | None, int | None]
    ) -> None:
        self._list, self._set, self._names, self._tuplelen = state
        self._index_groups = {}

    def _check_compatible_nd(self, other: IndexSetND[Any]) -> None:
        """Raise ValueError if both IndexSetND instances are populated with different arities.

        Parameters
        ----------
        other : IndexSetND

        Raises
        ------
        ValueError
            If both instances are populated and their tuple element lengths differ.
        """
        if (
            self._tuplelen is not None
            and other._tuplelen is not None
            and self._tuplelen != other._tuplelen
        ):
            raise ValueError(
                'input introduced tuple element(s) of different length (should be '
                f'{self._tuplelen})'
            )

    def __lt__(self, other: IndexSetND[Any], /) -> bool:
        # Rich comparison `self < other` (proper subset), if other is also of the same type.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)
        return self._set < other._set

    def __le__(self, other: IndexSetBase[Any] | tuple[IndexSet1D[Any], ...], /) -> bool:
        """Rich comparison method as a subset check: self <= other.

        Parameters
        ----------
        other : IndexSetND or tuple of IndexSet1D

        Returns
        -------
        bool

        Raises
        ------
        TypeError
            If checked with an object that's not IndexSetND or a tuple of IndexSet1D
        LookupError
            If the IndexSetND is empty and checked with a tuple of IndexSet1D
        ValueError
            If checked with an IndexSetND or tuple of IndexSet1D of different arity than the
            elements of the IndexSetND

        Examples
        --------
        >>> vals = IndexSet1D(range(10))
        >>> all_combinations = IndexSetND(vals, vals)
        >>> sparse_combinations = IndexSetND([(0, 0), (1, 4), (3, 1), (9, 6), (9, 9)])

        Direct subset check with another IndexSetND

        >>> sparse_combinations <= all_combinations
        True

        Subset check with a tuple of two IndexSet1D

        >>> sparse_combinations <= (vals, vals)
        True

        >>> fewer_vals = IndexSet1D(range(4))
        >>> sparse_combinations <= (fewer_vals, fewer_vals)
        False
        """
        if isinstance(other, IndexSetND):
            self._check_compatible_nd(other)
            return self._set <= other._set

        if isinstance(other, tuple) and all(isinstance(x, IndexSet1D) for x in other):
            if self._tuplelen is None:  # not populated
                raise LookupError(f'{self.__class__.__name__} is empty')
            if self._tuplelen != len(other):
                raise ValueError(
                    'tuple of IndexSet1D must be of the same length as the elements of '
                    f'{self.__class__.__name__}'
                )
            return all(elem[i] in vals._set for elem in self._list for i, vals in enumerate(other))

        return NotImplemented

    def __gt__(self, other: IndexSetND[Any], /) -> bool:
        # Rich comparison `self > other` (proper superset), if other is also of the same type.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)
        return self._set > other._set

    def __ge__(self, other: IndexSetND[Any], /) -> bool:
        # Rich comparison `self >= other` (superset), if other is also of the same type.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)
        return self._set >= other._set

    @staticmethod
    def _flatten(iterable: Iterable[Any]) -> Iterable[Any]:
        """Recursively flatten a nested iterable.

        Parameters
        ----------
        iterable : iterable
            Nested iterable.

        Yields
        ------
        Any
            Scalar values from the nested iterable.

        Examples
        --------
        >>> tuple(IndexSetND._flatten([0, (1, 2, (3, 4))]))
        (0, 1, 2, 3, 4)
        """
        for val in iterable:
            if _is_non_str_iterable(val):
                yield from IndexSetND._flatten(val)
            else:
                yield val

    @staticmethod
    def _check_alltuples(elems: list[Any]) -> None:
        """Check if all elements of a list are tuples containing 1-dim scalar values.

        Parameters
        ----------
        elems : list

        Raises
        ------
        TypeError
            If the list contains non-tuple element(s) or tuple element(s) with non-scalar value(s)
            (any iterable except string).
        """
        _check_all_tuples(elems, noun='element')

    @staticmethod
    def _check_tuplelen(elems: list[ElemNDT]) -> int:
        """Check if all tuple elements in a list are of same length, and return the length.

        Parameters
        ----------
        elems : list

        Returns
        -------
        int

        Raises
        ------
        ValueError
            If the list contains tuple elements of different lengths.
        ValueError
            If the tuple elements have length less than 2.
        """
        return _check_tuple_len(elems, noun='element', cls_1d='IndexSet1D')

    @override
    def _validate_elements(self, elems: list[ElemNDT]) -> bool:
        """Validate all elements of a list.

        Validation includes the following checks:
        * If the list contains non-tuple element(s) or tuple element(s) with non-scalar value(s).
        * If all tuple elements are of the same length.

        Parameters
        ----------
        elems : list

        Returns
        -------
        bool

        Raises
        ------
        TypeError
            If the list contains non-tuple element(s) or tuple element(s) with non-scalar value(s)
            (any iterable except string).
        ValueError
            If the list contains tuple elements of different lengths.
        ValueError
            If the tuple elements have length less than 2.
        """
        self._check_alltuples(elems)
        tuplelen = self._check_tuplelen(elems)
        if self._tuplelen is not None and self._tuplelen != tuplelen:
            raise ValueError(
                'input introduced tuple element(s) of different length (should be '
                f'{self._tuplelen})'
            )
        return True

    @override
    def _ensure_no_duplicates(self, elems: list[ElemNDT]) -> set[ElemNDT]:
        """Ensure that a list of elements has no duplicates and return a set of them.

        Parameters
        ----------
        elems : list

        Returns
        -------
        set

        Raises
        ------
        ValueError
            If the list of elements has any duplicates.

        Notes
        -----
        This method is called either when new elements are added to the IndexSet or when some of its
        elements are updated. Given that adding new elements will modify the IndexSet, we'll reset
        the following private attributes:
        (1) _index_groups : Clear this dict and reconstruct when the user calls `subset` or
            `squeeze` rather than defining a complicated logic to update it.
        """
        unique = super()._ensure_no_duplicates(elems)

        if self._index_groups:  # is pouplated
            self._index_groups.clear()
        self._tuplelen = len(elems[0])

        return unique

    @override
    def _add_unique_element(self, elem: ElemNDT) -> None:
        """Add a validated unique `elem` to ``_set`` and clear index groups.

        Parameters
        ----------
        elem : tuple
            Element to add.
        """
        super()._add_unique_element(elem)
        if self._index_groups:
            self._index_groups.clear()
        self._tuplelen = len(elem)

    def _reset_cache_and_tuplelen(self) -> None:
        """Clear `_index_groups` cache and sync `_tuplelen`."""
        if self._index_groups:  # is populated
            self._index_groups.clear()

        self._tuplelen = len(self._list[0]) if self._list else None

    @override
    def _remove_elements(self, elems: list[ElemNDT]) -> None:
        """Remove elements from the IndexSet.

        Parameters
        ----------
        elems : list

        Notes
        -----
        Given that removing elements will modify the IndexSet, we'll reset the following private
        attributes:
        (1) `_index_groups`: Clear this dict and reconstruct when the user calls `subset` or
            `squeeze` rather than defining a complicated logic to update it.
        (2) `_tuplelen`: Delete this attribute if all elements are removed from the IndexSet and
            redefine when the user adds new elements.
        """
        super()._remove_elements(elems)
        self._reset_cache_and_tuplelen()

    @override
    def clear(self) -> None:
        """Remove all elements from the IndexSet."""
        # Notes
        # -----
        # Given that removing elements will modify the IndexSet, we'll reset the following private
        # attributes:
        # (1) `_index_groups`: Clear this dict and reconstruct when the user calls `subset` or
        #     `squeeze` rather than defining a complicated logic to update it.
        # (2) `_tuplelen`: Delete this attribute if all elements are removed from the IndexSet and
        #     redefine when the user adds new elements.

        super().clear()
        self._reset_cache_and_tuplelen()

    @override
    def sort(
        self,
        *,
        key: Callable[[ElemNDT], SupportsRichComparison] | None = None,
        reverse: bool = False,
    ) -> None:
        """Sort the IndexSet in ascending order, in-place.

        Parameters
        ----------
        key : function, optional
            Function to be applied to each element to get comparison keys for sorting order, by
            default ``None``.
        reverse : bool, default ``False``
            Whether to sort in descending order.

        Raises
        ------
        TypeError
            When the IndexSet has non-comparable elements i.e., heterogeneous data types like `int`
            and `str` within the same IndexSet.
        """
        super()._sort_impl(key=key, reverse=reverse)
        if self._index_groups:  # is populated
            self._index_groups.clear()

    @override
    def reverse(self) -> None:
        """Reverse the order of elements of the IndexSet, in-place."""
        super().reverse()
        if self._index_groups:  # is populated
            self._index_groups.clear()

    def __add__(self, other: Iterable[Any], /) -> IndexSetND[Any]:
        # Concatenate `self` with `other` and return a new instance.
        return IndexSetND(self._concat_list(other), names=self.names)

    def intersection(self, *others: Iterable[object]) -> IndexSetND[ElemNDT]:
        """Return a new IndexSetND with elements common to the IndexSetND and all others.

        The new IndexSetND will have the same `names` attribute as the original.

        Parameters
        ----------
        *others : iterable

        Returns
        -------
        IndexSetND

        Raises
        ------
        ValueError
            If `self` and any `IndexSetND` in `others` are both populated with different arities.
        """
        for other in others:
            if _is_indexset_nd(other):
                self._check_compatible_nd(other)
        elems = self._intersection_list(*others)
        return IndexSetND._from_validated(elems, set(elems), names=self._names)

    def union(self, *others: Iterable[Any]) -> IndexSetND[Any]:
        """Return a new IndexSetND with elements from the IndexSetND and all others.

        The new IndexSetND will have the same `names` attribute as the original.

        Parameters
        ----------
        *others : iterable

        Returns
        -------
        IndexSetND

        Raises
        ------
        TypeError
            If any input in `others` is not iterable or introduces non-tuple element(s) or tuple
            element(s) containing non-scalar value(s) (any iterable except string).
        ValueError
            If any input in `others` introduces tuple elements of different length or length less
            than 2.
        """
        return IndexSetND(self._union_list(*others), names=self.names)

    def difference(self, *others: Iterable[object]) -> IndexSetND[ElemNDT]:
        """Return a new IndexSetND with elements in the IndexSetND that are not in the others.

        The new IndexSetND will have the same `names` attribute as the original.

        Parameters
        ----------
        *others : iterable

        Returns
        -------
        IndexSetND

        Raises
        ------
        ValueError
            If `self` and any `IndexSetND` in `others` are both populated with different arities.
        """
        for other in others:
            if _is_indexset_nd(other):
                self._check_compatible_nd(other)
        elems = self._difference_list(*others)
        return IndexSetND._from_validated(elems, set(elems), names=self._names)

    def symmetric_difference(self, other: Iterable[Any]) -> IndexSetND[Any]:
        """Return a new IndexSetND with elements in either the IndexSetND or other but not both.

        The new IndexSetND will have the same `names` attribute as the original.

        Parameters
        ----------
        other : iterable

        Returns
        -------
        IndexSetND

        Raises
        ------
        TypeError
            If `other` is not iterable or introduces non-tuple element(s) or tuple element(s)
            containing non-scalar value(s) (any iterable except string).
        ValueError
            If `other` introduces tuple elements of different length or length less than 2.
        """
        return IndexSetND(self._symmetric_difference_list(other), names=self.names)

    def __and__(self, other: IndexSetND[Any]) -> IndexSetND[Any]:
        # Set operation `self & other` (intersection), if other is also of the same type.
        # Returns a new instance with the same `names` attribute.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)
        elems = [x for x in self._list if x in other._set]
        return IndexSetND._from_validated(elems, self._set & other._set, names=self._names)

    def __iand__(self, other: IndexSetND[Any]) -> IndexSetND[Any]:
        # In-place set operation `self &= other` (intersection), if other is also of the same type.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)

        self._list = [x for x in self._list if x in other._set]
        self._set &= other._set
        self._reset_cache_and_tuplelen()

        return self

    def __or__(self, other: IndexSetND[Any]) -> IndexSetND[Any]:
        # Set operation `self | other` (union), if other is also of the same type.
        # Returns a new instance with the same `names` attribute.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)
        elems = self._list + [x for x in other._list if x not in self._set]
        return IndexSetND._from_validated(elems, self._set | other._set, names=self._names)

    def __ior__(self, other: IndexSetND[ElemNDT]) -> IndexSetND[ElemNDT]:  # type: ignore[misc]
        # In-place set operation `self |= other` (union), if other is also of the same type.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)

        self._list.extend(x for x in other._list if x not in self._set)
        self._set |= other._set
        self._reset_cache_and_tuplelen()

        return self

    def __sub__(self, other: IndexSetND[Any]) -> IndexSetND[Any]:
        # Set operation `self - other` (difference), if other is also of the same type.
        # Returns a new instance with the same `names` attribute.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)
        elems = [x for x in self._list if x not in other._set]
        return IndexSetND._from_validated(elems, self._set - other._set, names=self._names)

    def __isub__(self, other: IndexSetND[Any]) -> IndexSetND[Any]:
        # In-place set operation `self -= other` (difference), if other is also of the same type.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)

        self._list = [x for x in self._list if x not in other._set]
        self._set -= other._set
        self._reset_cache_and_tuplelen()

        return self

    def __xor__(self, other: IndexSetND[Any]) -> IndexSetND[Any]:
        # Set operation `self ^ other` (symmetric difference), if other is also of the same type.
        # Returns a new instance with the same `names` attribute.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)
        elems = [x for x in self._list if x not in other._set] + [
            x for x in other._list if x not in self._set
        ]
        return IndexSetND._from_validated(elems, self._set ^ other._set, names=self._names)

    def __ixor__(self, other: IndexSetND[ElemNDT]) -> IndexSetND[ElemNDT]:  # type: ignore[misc]
        # In-place set operation `self ^= other` (sym diff), if other is also of the same type.
        if not isinstance(other, IndexSetND):
            return NotImplemented
        self._check_compatible_nd(other)

        self._list = [x for x in self._list if x not in other._set] + [
            x for x in other._list if x not in self._set
        ]
        self._set ^= other._set
        self._reset_cache_and_tuplelen()

        return self

    def _groupby(self, *indices: int) -> IndexGroup[ElemNDT]:
        """Group subsets of the IndexSet that correspond to given dimension indices.

        This method does not apply any validation checks and only includes the core logic of the
        functionality.

        Parameters
        ----------
        *indices : int
            Dimension indices i.e., position indices of N-dim to group.

        Returns
        -------
        defaultdict of tuple to list of tuple
            * Keys: Unique combinations of N-dim tuple element values at given dimension indices.
            * Values: Tuple elements corresponding to the keys, if any (or an empty list otherwise).

        Examples
        --------
        >>> triple = IndexSetND([('A', 0, 0), ('A', 1, 2), ('B', 1, 2)])

        Group by the first dimension index:

        >>> triple._groupby(0)
        defaultdict(<class 'list'>, {('A',): [('A', 0, 0), ('A', 1, 2)], ('B',): [('B', 1, 2)]})

        Group by the second and third dimension indices:

        >>> triple._groupby(1, 2)
        defaultdict(<class 'list'>, {(0, 0): [('A', 0, 0)], (1, 2): [('A', 1, 2), ('B', 1, 2)]})
        """
        if indices in self._index_groups:
            return self._index_groups[indices]

        group = _build_key_groups(self._list, indices)
        self._index_groups[indices] = group
        return group

    def subset(self, *pattern: Hashable) -> list[ElemNDT]:
        """Get a subset of the IndexSet with a wildcard pattern.

        Parameters
        ----------
        *pattern : Any
            The pattern requires one value for each dimension of the N-dim tuple element. The
            single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        list

        Raises
        ------
        LookupError
            If the IndexSet is empty.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple elements.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        >>> triple = IndexSetND([(0, 7, 'A'), (0, 8, 'B'), (0, 9, 'B'), (1, 7, 'A'), (1, 8, 'B')])

        Select the subset having ``0`` at the first dimension index.

        >>> triple.subset(0, '*', '*')
        [(0, 7, 'A'), (0, 8, 'B'), (0, 9, 'B')]

        Select the subset having ``0`` at the first and ``'B'`` at the third dimension index:

        >>> triple.subset(0, '*', 'B')
        [(0, 8, 'B'), (0, 9, 'B')]
        """
        return self._subset(*pattern)

    def _subset(self, *pattern: Any) -> list[ElemNDT]:
        """Validate pattern and return matching subset via index groups cache.

        Parameters
        ----------
        *pattern : Any
            Wildcard pattern with one entry per tuple dimension.

        Returns
        -------
        list
            Matching tuple elements in insertion order.

        Raises
        ------
        LookupError
            If the IndexSet is empty.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple elements.
        ValueError
            If the pattern has no wildcard or all wildcards.
        """
        if self._tuplelen is None:  # is empty
            raise LookupError(f'{self.__class__.__name__} is empty')

        indices, given = _parse_wildcard_pattern(pattern, self._tuplelen, noun='element')

        # Use get instead of __getitem__ because we don't want to update the defaultdict[list] (with
        # an empty list) for keys that are not preset prior to returning the empty list. Return a
        # shallow copy so mutating the result cannot corrupt the cached `_index_groups` list.
        matched = self._groupby(*indices).get(given)
        return matched.copy() if matched is not None else []

    def squeeze(
        self, *indices: int, names: SequenceNotStr[str] | None = None
    ) -> IndexSet1D[Hashable] | IndexSetND[tuple[Hashable, ...]]:
        """Squeeze the IndexSet for given dimension indices to get a new IndexSet.

        Parameters
        ----------
        *indices : int
            Dimension indices i.e., position indices of N-dim to squeeze.
        names : sequence of str, optional
            Names to refer to each dimension of the squeezed elements.

        Returns
        -------
        IndexSet1D or IndexSetND

        Raises
        ------
        LookupError
            If the IndexSet is empty.
        TypeError
            If any dimension index is not an integer.
        ValueError
            If no dimension index is given or all dimension indices are given.
        ValueError
            If any dimension index is invalid (exceeds the length of N-dim tuple element) or
            repeated.
        ValueError
            If the `names` sequence has multiple elements when squeezing for one dimension index.

        Examples
        --------
        >>> triple = IndexSetND([('A', 0, 0), ('A', 1, 2), ('B', 1, 2)])

        Squeeze for the first dimension index:

        >>> triple.squeeze(0, names=['letter'])
        IndexSet1D: (letter)
        ['A', 'B']

        Squeeze for the second and third dimension indices:

        >>> triple.squeeze(1, 2, names=['one', 'two'])
        IndexSetND: (one, two)
        [(0, 0), (1, 2)]
        """
        return self._squeeze(*indices, names=names)

    def _squeeze_1d(self, index: int, *, name: str | None = None) -> IndexSet1D[Hashable]:
        """Extract one dimension into an IndexSet1D without re-validating ``index``.

        Parameters
        ----------
        index : int
            Position of the tuple dimension to extract.
        name : str, optional
            Name for the resulting IndexSet1D.

        Returns
        -------
        IndexSet1D
            IndexSet of the extracted dimension.
        """
        return IndexSet1D((key[0] for key in self._groupby(index)), name=name)

    def _squeeze(
        self, *indices: int, names: SequenceNotStr[str] | None = None
    ) -> IndexSet1D[Hashable] | IndexSetND[tuple[Hashable, ...]]:
        """Validate indices and return squeezed IndexSet via index groups cache.

        Parameters
        ----------
        *indices : int
            Positions of tuple dimensions to retain.
        names : sequence of str, optional
            Optional name(s) for the resulting IndexSet.

        Returns
        -------
        IndexSet1D or IndexSetND
            Reduced IndexSet spanning the requested dimensions.

        Raises
        ------
        LookupError
            If the IndexSet is empty.
        TypeError
            If any dimension index is not an integer.
        ValueError
            If no dimension index is given or all dimension indices are given.
        ValueError
            If any dimension index is invalid (exceeds the length of N-dim tuple element) or
            repeated.
        ValueError
            If the `names` sequence has multiple elements when squeezing for one dimension index.
        """
        if self._tuplelen is None:  # is empty
            raise LookupError(f'{self.__class__.__name__} is empty')

        if not all(isinstance(idx, int) and not isinstance(idx, bool) for idx in indices):
            raise TypeError('dimension indices should be integers')
        if len(indices) == 0:
            raise ValueError('dimension indices are required')
        invalid = [idx for idx in indices if idx not in range(self._tuplelen)]
        if invalid:
            raise ValueError(
                f'dimension indices {invalid} are invalid.. {self.__class__.__name__} has elements '
                f'of length {self._tuplelen}'
            )
        if len(set(indices)) < len(indices):
            raise ValueError('dimension indices cannot contain duplicates')
        if len(indices) == self._tuplelen:
            raise ValueError(
                '`squeeze` does not work with all dimension indices; use the '
                f'{self.__class__.__name__} directly'
            )

        # if multiple indices, encapsulate in IndexSetND
        if len(indices) > 1:
            return IndexSetND(self._groupby(*indices), names=names)

        # if only one index, encapsulate in IndexSet1D
        if names:
            if len(names) > 1:
                raise ValueError(
                    '`names` should have only one name when squeezing for one dimension index'
                )
            name = names[0]
        else:
            name = None

        return self._squeeze_1d(indices[0], name=name)
