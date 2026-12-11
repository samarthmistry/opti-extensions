# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""ParamDict data structures."""

from __future__ import annotations

import statistics
from collections import abc
from collections.abc import Collection, Hashable, Iterable, Mapping, MutableMapping
from typing import TYPE_CHECKING, Any, Literal, cast, overload

from typing_extensions import Self, Unpack

from ._dict_mixins import Dict1DMixin, DictBaseMixin, DictNDMixin, _is_dict_base
from ._helpers import (
    _check_all_scalars,
    _check_all_tuples,
    _check_tuple_len,
    _is_mapping,
    _validate_str_sequence,
)
from ._index_sets import IndexGroup
from ._typing import (
    DefaultT,
    Elem1DT,
    Elem1DU,
    ElemNDT,
    ElemNDU,
    ElemT,
    ParamT,
    ParamValT,
    SequenceNotStr,
    Ts,
)

if TYPE_CHECKING:
    import pandas as pd


class _RAISE_KEYERROR:
    __slots__ = ()


_raise_keyerror = _RAISE_KEYERROR()


def _sum_values(values: Iterable[ParamT]) -> ParamT:
    """Sum non-empty parameter values while preserving ``ParamT`` precision.

    Parameters
    ----------
    values : iterable of int or float
        Parameter values to sum.

    Returns
    -------
    int or float
        Sum of the values.
    """
    it = iter(values)
    return sum(it, next(it))


class ParamDictBase(DictBaseMixin[ElemT, ParamT], MutableMapping[ElemT, ParamT]):
    """Base class for custom mappings to define parameters.

    Provides runtime type checks to ensure parameter values are `int` or `float`.

    Parameters
    ----------
    mapping : dict or dict-like mapping
        Input data to be encapsulated in the ParamDict.

    Raises
    ------
    TypeError
        If input includes value(s) that are not int or float.
    """

    # Private attributes
    # ------------------
    # _data : dict
    #     Underlying dictionary of keys and parameter values.

    __slots__ = ('_data',)

    def __init__(self, mapping: Mapping[ElemT, ParamT], /) -> None:
        if any(not self._is_valid_value_type(x) for x in mapping.values()):
            raise TypeError("input mapping's values should be either int or float")

        self._data: dict[ElemT, ParamT] = dict(mapping)
        """Underlying dictionary of parameter values."""

    @staticmethod
    def _is_valid_value_type(value: Any) -> bool:
        """Check if the type of a value is valid (either int or float, excluding bool) or not.

        Parameters
        ----------
        value : Any

        Returns
        -------
        bool
        """
        return isinstance(value, int | float) and not isinstance(value, bool)

    def _validate_keys(self, keys: Collection[Any]) -> None:
        """Validate new keys before inserting into ``_data``.

        Parameters
        ----------
        keys : collection
            Keys to validate.
        """

    def _on_keys_changed(self) -> None:
        """Handle key insertions or removals."""

    def _check_compatible_mapping(self, other: object) -> None:
        """Reject incompatible mapping dimensions before merging or updating.

        Parameters
        ----------
        other : object
            Candidate mapping or iterable being merged.

        Raises
        ------
        TypeError
            If `other` is a custom mapping with incompatible dimensionality.
        """
        if _is_dict_base(other) and other._is_nd != self._is_nd:
            raise TypeError(
                f'{self.__class__.__name__} cannot be updated with {type(other).__name__}'
            )

    def __setitem__(self, key: ElemT, value: ParamT, /) -> None:
        # Set `self[key]` to `value`.
        if not self._is_valid_value_type(value):
            raise TypeError('`value` should be either int or float')
        try:
            in_data = key in self._data
        except TypeError:
            self._validate_keys([key])
            raise
        if in_data:
            self._data[key] = value
            return
        self._validate_keys([key])
        self._data[key] = value
        self._on_keys_changed()

    def __delitem__(self, key: ElemT, /) -> None:
        # Remove `self[key]`.
        del self._data[key]
        self._on_keys_changed()

    def clear(self) -> None:
        """Remove all items from the ParamDict."""
        self._data.clear()
        self._on_keys_changed()

    @overload
    def pop(self, key: ElemT, /) -> ParamT: ...  # numpydoc ignore=GL08

    @overload
    def pop(self, key: ElemT, default: ParamT, /) -> ParamT: ...  # numpydoc ignore=GL08

    @overload
    def pop(
        self, key: ElemT, default: DefaultT, /
    ) -> ParamT | DefaultT: ...  # numpydoc ignore=GL08

    def pop(
        self, key: ElemT, default: DefaultT | _RAISE_KEYERROR = _raise_keyerror, /
    ) -> ParamT | DefaultT:
        """Remove the specified key and return its parameter value, or the default if not found.

        Parameters
        ----------
        key : key
        default : Any, optional

        Returns
        -------
        int or float or ``default``

        Raises
        ------
        KeyError
            If key not found in the ParamDict and `default` is not provided.
        """
        if isinstance(default, _RAISE_KEYERROR):
            val = self._data.pop(key)
            self._on_keys_changed()
            return val
        if key in self._data:
            val = self._data.pop(key)
            self._on_keys_changed()
            return val
        return default

    def popitem(self) -> tuple[ElemT, ParamT]:
        """Remove and return the last inserted key and parameter value pair from the ParamDict.

        Returns
        -------
        (key, int or float)
            Tuple of key, parameter value.

        Raises
        ------
        KeyError
            If the ParamDict is empty.
        """
        item = self._data.popitem()
        self._on_keys_changed()
        return item

    def setdefault(self, key: ElemT, default: ParamT, /) -> ParamT:
        """Get the parameter value for the specified key, or the default if not found.

        If the key is not found, insert it with the parameter value of default in the ParamDict.

        Parameters
        ----------
        key : key
        default : int or float

        Returns
        -------
        int or float

        Raises
        ------
        TypeError
            If `default` is not int or float, or if `key` has an invalid type.
        ValueError
            If `key` is invalid (e.g., tuple key of different length in ParamDictND).
        """
        if not self._is_valid_value_type(default):
            raise TypeError('`default` should be either int or float')
        try:
            in_data = key in self._data
        except TypeError:
            self._validate_keys([key])
            raise
        if in_data:
            return self._data[key]
        self._validate_keys([key])
        self._data[key] = default
        self._on_keys_changed()
        return default

    def update(self, other: Any = (), /, **kwargs: ParamT) -> None:
        """Update the ParamDict atomically with key/value pairs from `other` and `kwargs`.

        Validates all incoming keys and values before mutating ``self`` so a validation failure
        leaves the ParamDict unchanged.

        Parameters
        ----------
        other : Mapping or iterable of (key, value), optional
            Source of key/value pairs to insert or overwrite.
        **kwargs : int or float
            Additional keyword key/value pairs (for string-keyed ParamDict1D).

        Raises
        ------
        TypeError
            If `other` has incompatible dimensionality, invalid key types, or non-numeric values.
        ValueError
            If `other` introduces tuple keys of inconsistent or mismatched arity.
        """
        self._check_compatible_mapping(other)

        new_items: dict[Any, Any] = {}
        if _is_mapping(other):
            new_items.update(other)
        elif hasattr(other, 'keys'):
            for k in other.keys():
                new_items[k] = other[k]
        else:
            for k, v in other:
                new_items[k] = v
        if kwargs:
            new_items.update(kwargs)

        if not new_items:
            return

        self._validate_keys(new_items.keys())
        if any(not self._is_valid_value_type(v) for v in new_items.values()):
            raise TypeError("input mapping's values should be either int or float")

        has_new_keys = not (new_items.keys() <= self._data.keys())
        self._data.update(new_items)
        if has_new_keys:
            self._on_keys_changed()

    def _ensure_nonempty(self, stat_name: str) -> None:
        """Raise ``StatisticsError`` when calculating ``stat_name`` on an empty ParamDict.

        Parameters
        ----------
        stat_name : str
            Name of the statistic being calculated.

        Raises
        ------
        StatisticsError
            If the ParamDict is empty.
        """
        if not self._data:
            raise statistics.StatisticsError(
                f'Cannot calculate `{stat_name}` as the ParamDict is empty'
            )


class ParamDict1D(ParamDictBase[Elem1DT, ParamT], Dict1DMixin[Elem1DT, ParamT]):
    """Custom mapping data structure to define parameters with 1-dim scalar keys.

    Requires all keys to be unique scalars (such as `int`, `str`, `pd.Timestamp`, etc.) and all
    values to be `int` or `float`.

    Parameters
    ----------
    mapping : dict or dict-like mapping, optional
        Input data to be encapsulated in the ParamDict.
    key_name : str, optional
        Name to refer to 1-dim scalar keys - not used internally, and solely for user reference.
    value_name : str, optional
        Name to refer to parameter values - not used internally, and solely for user reference.

    Raises
    ------
    TypeError
        If `mapping` is not a dict or dict-like mapping.
    TypeError
        If input includes key(s) that are not scalar (any iterable except string).
    TypeError
        If input includes value(s) that are not int or float.

    See Also
    --------
    ParamDictND : For N-dim tuple keys.

    Examples
    --------
    Constructing empty to populate later:

    >>> ParamDict1D()
    ParamDict1D:
    {}

    Constructing with a mapping:

    >>> ParamDict1D(
    ...     {'JAN': 31, 'FEB': 28, 'MAR': 31},
    ...     key_name='MONTH',
    ...     value_name='DAYS',
    ... )
    ParamDict1D: MONTH -> DAYS
    {'JAN': 31, 'FEB': 28, 'MAR': 31}
    """

    __slots__ = ('_key_name', '_value_name')

    def __init__(
        self,
        mapping: Mapping[Elem1DT, ParamT] | None = None,
        /,
        *,
        key_name: str | None = None,
        value_name: str | None = None,
    ) -> None:
        self.key_name = key_name
        self.value_name = value_name

        if mapping is None:
            super().__init__({})
        else:
            if not isinstance(mapping, abc.Mapping):
                raise TypeError('input should be a dict or dict-like mapping')
            _check_all_scalars(mapping.keys(), noun='key')
            super().__init__(mapping)

    def _validate_keys(self, keys: Collection[Any]) -> None:
        """Validate new keys before inserting into ``_data``.

        Parameters
        ----------
        keys : collection
            Keys to validate.
        """
        _check_all_scalars(keys, noun='key')

    @staticmethod
    def _from_validated(
        data: dict[Elem1DU, ParamValT],
        *,
        key_name: str | None = None,
        value_name: str | None = None,
    ) -> ParamDict1D[Elem1DU, ParamValT]:
        """Construct a ParamDict1D directly from pre-validated data.

        Parameters
        ----------
        data : dict
            Validated mapping of scalar keys to numeric values.
        key_name : str, optional
            Optional key dimension name.
        value_name : str, optional
            Optional value name.

        Returns
        -------
        ParamDict1D
        """
        obj = cast('ParamDict1D[Elem1DU, ParamValT]', object.__new__(ParamDict1D))
        obj.key_name = key_name
        obj.value_name = value_name
        obj._data = data
        return obj

    def copy(self) -> ParamDict1D[Elem1DT, ParamT]:
        """Return a shallow copy of the ParamDict1D.

        Returns
        -------
        ParamDict1D
        """
        return ParamDict1D._from_validated(
            self._data.copy(), key_name=self._key_name, value_name=self._value_name
        )

    def __copy__(self) -> ParamDict1D[Elem1DT, ParamT]:
        return self.copy()

    def __or__(self, other: Mapping[Any, Any]) -> ParamDict1D[Any, Any]:
        if not isinstance(other, abc.Mapping) or isinstance(other, DictNDMixin):
            return NotImplemented
        res: ParamDict1D[Any, Any] = self.copy()
        res.update(other)
        return res

    def __ror__(self, other: Mapping[Any, Any]) -> ParamDict1D[Any, Any]:
        if not isinstance(other, abc.Mapping) or isinstance(other, DictNDMixin):
            return NotImplemented
        res: ParamDict1D[Any, Any] = ParamDict1D(
            other, key_name=self._key_name, value_name=self._value_name
        )
        res._data.update(self._data)
        return res

    def __ior__(self, other: Mapping[Any, Any]) -> Self:
        if not isinstance(other, abc.Mapping) or isinstance(other, DictNDMixin):
            return NotImplemented
        self.update(other)
        return self

    def lookup(self, key: Elem1DT) -> ParamT | Literal[0]:
        """Get the parameter value for the specified key, or zero if it is not found.

        Parameters
        ----------
        key : key

        Returns
        -------
        int or float

        Examples
        --------
        >>> inventory = ParamDict1D({'chair': 100, 'table': 10, 'shelf': 5, 'sofa': 3})
        >>> inventory.lookup('chair')
        100
        >>> inventory.lookup('desk')
        0
        """
        return super().lookup(key)

    @classmethod
    def from_series(
        cls,
        series: pd.Series[ParamValT],
        *,
        key_name: str | None = None,
        value_name: str | None = None,
    ) -> ParamDict1D[Hashable, ParamValT]:
        """Create a ParamDict1D from a pandas Series.

        Parameters
        ----------
        series : Series
            Input pandas Series whose index labels form keys and values form parameters.
        key_name : str, optional
            Name for the parameter keys. If not provided, defaults to the Series' `index.name`
            (as str) if set, or None.
        value_name : str, optional
            Name for the parameter values. If not provided, defaults to the Series' `name`
            (as str) if set, or None.

        Returns
        -------
        ParamDict1D

        Raises
        ------
        ValueError
            If the Series index contains duplicate labels.
        TypeError
            If the Series has a MultiIndex (multi-level index).
        TypeError
            If the Series index contains non-scalar labels (any iterable except string).
        TypeError
            If the Series values are not int or float.

        See Also
        --------
        ParamDict1D.from_dataframe : Create a ParamDict1D from DataFrame columns.
        ParamDictND.from_series : Create a ParamDictND from a MultiIndex Series.
        ParamDictND.from_dataframe : Create a ParamDictND from DataFrame columns.

        Examples
        --------
        >>> import pandas as pd
        >>> from opti_extensions import ParamDict1D
        >>> s = pd.Series(
        ...     [200, 500], index=pd.Index(['chair', 'desk'], name='PRODUCT'), name='UNITS'
        ... )
        >>> ParamDict1D.from_series(s)
        ParamDict1D: PRODUCT -> UNITS
        {'chair': 200, 'desk': 500}
        >>> ParamDict1D.from_series(s, key_name='ITEM', value_name='QTY')
        ParamDict1D: ITEM -> QTY
        {'chair': 200, 'desk': 500}
        """
        if getattr(series.index, 'nlevels', 1) > 1:
            raise TypeError(
                'MultiIndex is not supported by ParamDict1D; use ParamDictND.from_series'
            )
        if not series.empty:
            _check_all_scalars(series.index, noun='key')
            if series.index.has_duplicates:
                raise ValueError(f'{series.__class__.__name__} has duplicate index-label(s)')
        if key_name is None and series.index.name is not None:
            key_name = str(series.index.name)
        if value_name is None and series.name is not None:
            value_name = str(series.name)
        data = series.to_dict()
        if any(not cls._is_valid_value_type(v) for v in data.values()):
            raise TypeError("input mapping's values should be either int or float")
        return ParamDict1D._from_validated(data, key_name=key_name, value_name=value_name)

    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        key_col: str,
        value_col: str,
        key_name: str | None = None,
        value_name: str | None = None,
    ) -> ParamDict1D[Hashable, int | float]:
        """Create a ParamDict1D from two columns of a pandas DataFrame.

        Parameters
        ----------
        df : DataFrame
            Input pandas DataFrame.
        key_col : str
            Name of column to use for parameter keys.
        value_col : str
            Name of column to use for parameter values.
        key_name : str, optional
            Name for the parameter keys. If not provided, defaults to `key_col`.
        value_name : str, optional
            Name for the parameter values. If not provided, defaults to `value_col`.

        Returns
        -------
        ParamDict1D

        Raises
        ------
        ValueError
            If the `key_col` contains duplicate values.
        KeyError
            If `key_col` or `value_col` is not found in DataFrame columns.
        TypeError
            If `key_col` contains non-scalar values (any iterable except string).
        TypeError
            If `value_col` contains values that are not int or float.

        See Also
        --------
        ParamDict1D.from_series : Create a ParamDict1D from a pandas Series.
        ParamDictND.from_dataframe : Create a ParamDictND from DataFrame columns.
        ParamDictND.from_series : Create a ParamDictND from a MultiIndex Series.

        Examples
        --------
        >>> import pandas as pd
        >>> from opti_extensions import ParamDict1D
        >>> df = pd.DataFrame({'PRODUCT': ['chair', 'desk'], 'UNITS': [200, 500]})
        >>> ParamDict1D.from_dataframe(df, key_col='PRODUCT', value_col='UNITS')
        ParamDict1D: PRODUCT -> UNITS
        {'chair': 200, 'desk': 500}
        >>> ParamDict1D.from_dataframe(
        ...     df, key_col='PRODUCT', value_col='UNITS', key_name='ITEM', value_name='QTY'
        ... )
        ParamDict1D: ITEM -> QTY
        {'chair': 200, 'desk': 500}
        """
        s = df[value_col].set_axis(df[key_col])
        k_name = key_name if key_name is not None else key_col
        v_name = value_name if value_name is not None else value_col
        return cls.from_series(s, key_name=k_name, value_name=v_name)

    def sum(self) -> ParamT:
        """Calculate the sum of parameter values.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty.

        Examples
        --------
        >>> inventory = ParamDict1D({'chair': 100, 'table': 10, 'shelf': 5, 'sofa': 3})
        >>> inventory.sum()
        118
        """
        self._ensure_nonempty('sum')
        return _sum_values(self.values())

    def min(self) -> ParamT:
        """Calculate the minimum of parameter values.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty.

        Examples
        --------
        >>> inventory = ParamDict1D({'chair': 100, 'table': 10, 'shelf': 5, 'sofa': 3})
        >>> inventory.min()
        3
        """
        self._ensure_nonempty('min')
        return min(self.values())

    def max(self) -> ParamT:
        """Calculate the maximum of parameter values.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty.

        Examples
        --------
        >>> inventory = ParamDict1D({'chair': 100, 'table': 10, 'shelf': 5, 'sofa': 3})
        >>> inventory.max()
        100
        """
        self._ensure_nonempty('max')
        return max(self.values())

    def mean(self) -> int | float:
        """Calculate the mean of parameter values.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty.

        Examples
        --------
        >>> inventory = ParamDict1D({'chair': 100, 'table': 10, 'shelf': 5, 'sofa': 3})
        >>> inventory.mean()
        29.5
        """
        self._ensure_nonempty('mean')
        return statistics.mean(self.values())

    def median(self) -> int | float:
        """Calculate the median of parameter values.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty.

        Examples
        --------
        >>> inventory = ParamDict1D({'chair': 100, 'table': 10, 'shelf': 5, 'sofa': 3})
        >>> inventory.median()
        7.5
        """
        self._ensure_nonempty('median')
        return statistics.median(self.values())

    def median_high(self) -> ParamT:
        """Calculate the high median of parameter values.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty.

        Examples
        --------
        >>> inventory = ParamDict1D({'chair': 100, 'table': 10, 'shelf': 5, 'sofa': 3})
        >>> inventory.median_high()
        10
        """
        self._ensure_nonempty('median_high')
        return statistics.median_high(self.values())

    def median_low(self) -> ParamT:
        """Calculate the low median of parameter values.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty.

        Examples
        --------
        >>> inventory = ParamDict1D({'chair': 100, 'table': 10, 'shelf': 5, 'sofa': 3})
        >>> inventory.median_low()
        5
        """
        self._ensure_nonempty('median_low')
        return statistics.median_low(self.values())


class ParamDictND(ParamDictBase[ElemNDT, ParamT], DictNDMixin[ElemNDT, ParamT]):
    """Custom mapping data structure to define parameters with N-dim tuple keys.

    Requires all keys to be unique tuples of the same length, each containing 'N' scalars (such as
    `int`, `str`, `pd.Timestamp`, etc.) and all values to be `int` or `float`.

    Parameters
    ----------
    mapping : dict or dict-like mapping, optional
        Input data to be encapsulated in the ParamDict.
    key_names : sequence of str, optional
        Names to refer to each dimension of N-dim tuple keys - not used internally, and solely for
        user reference.
    value_name : str, optional
        Name to refer to parameter values - not used internally, and solely for user reference.

    Raises
    ------
    TypeError
        If `mapping` is not a dict or dict-like mapping.
    TypeError
        If input includes key(s) that are not tuples or tuple key(s) containing non-scalar value(s)
        (any iterable except string).
    ValueError
        If input includes tuple keys of different lengths.
    ValueError
        If input includes tuple keys of length less than 2.
    TypeError
        If input includes values that are not int or float.

    See Also
    --------
    ParamDict1D : For 1-dim scalar keys.

    Examples
    --------
    Constructing empty to populate later:

    >>> ParamDictND()
    ParamDictND:
    {}

    Constructing with a mapping:

    >>> ParamDictND(
    ...     {('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15},
    ...     key_names=('ORI', 'DES'),
    ...     value_name='DEMAND',
    ... )
    ParamDictND: (ORI, DES) -> DEMAND
    {('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15}
    """

    __slots__ = ('_key_names', '_value_name', '_tuplelen', '_index_groups')

    def __init__(
        self,
        mapping: Mapping[Any, Any] | None = None,
        /,
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> None:
        self.key_names = key_names
        self.value_name = value_name
        self._index_groups: dict[tuple[int, ...], IndexGroup[ElemNDT]] = {}
        self._tuplelen: int | None = None

        if mapping is None:
            super().__init__({})
        else:
            if not isinstance(mapping, abc.Mapping):
                raise TypeError('input should be a dict or dict-like mapping')
            if mapping:
                _check_all_tuples(mapping.keys(), noun='key')
                self._tuplelen = _check_tuple_len(mapping.keys(), noun='key', cls_1d='ParamDict1D')
            super().__init__(mapping)

    def _validate_keys(self, keys: Collection[Any]) -> None:
        """Validate new keys before inserting into ``_data``.

        Parameters
        ----------
        keys : collection
            Keys to validate.
        """
        _check_all_tuples(keys, noun='key')
        _check_tuple_len(keys, expected=self._tuplelen, noun='key', cls_1d='ParamDict1D')

    def _on_keys_changed(self) -> None:
        """Handle key insertions or removals."""
        if self._index_groups:
            self._index_groups.clear()
        self._tuplelen = len(next(iter(self._data))) if self._data else None

    @staticmethod
    def _from_validated(
        data: dict[ElemNDU, ParamValT],
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
        tuplelen: int | None = None,
    ) -> ParamDictND[ElemNDU, ParamValT]:
        """Construct a ParamDictND directly from pre-validated data.

        Parameters
        ----------
        data : dict
            Validated mapping of uniform N-dim tuple keys to numeric values.
        key_names : sequence of str, optional
            Optional dimension names for tuple keys.
        value_name : str, optional
            Optional value name.
        tuplelen : int, optional
            Arity of tuple keys, inferred from `data` if populated.

        Returns
        -------
        ParamDictND
        """
        obj = cast('ParamDictND[ElemNDU, ParamValT]', object.__new__(ParamDictND))
        obj._key_names = (
            _validate_str_sequence(key_names, 'key_names') if key_names is not None else None
        )
        obj.value_name = value_name
        obj._data = data
        obj._index_groups = {}
        obj._tuplelen = len(next(iter(data))) if tuplelen is None and data else tuplelen
        return obj

    def copy(self) -> ParamDictND[ElemNDT, ParamT]:
        """Return a shallow copy of the ParamDictND.

        Returns
        -------
        ParamDictND
        """
        return ParamDictND._from_validated(
            self._data.copy(),
            key_names=self._key_names,
            value_name=self._value_name,
            tuplelen=self._tuplelen,
        )

    def __copy__(self) -> ParamDictND[ElemNDT, ParamT]:
        return self.copy()

    def __getstate__(
        self,
    ) -> tuple[dict[ElemNDT, ParamT], list[str] | None, str | None, int | None]:
        return (self._data, self._key_names, self._value_name, self._tuplelen)

    def __setstate__(
        self, state: tuple[dict[ElemNDT, ParamT], list[str] | None, str | None, int | None]
    ) -> None:
        self._data, self._key_names, self._value_name, self._tuplelen = state
        self._index_groups = {}

    def __or__(self, other: Mapping[Any, Any]) -> ParamDictND[Any, Any]:
        if not isinstance(other, abc.Mapping) or isinstance(other, Dict1DMixin):
            return NotImplemented
        res: ParamDictND[Any, Any] = self.copy()
        res.update(other)
        return res

    def __ror__(self, other: Mapping[Any, Any]) -> ParamDictND[Any, Any]:
        if not isinstance(other, abc.Mapping) or isinstance(other, Dict1DMixin):
            return NotImplemented
        res: ParamDictND[Any, Any] = ParamDictND(
            other, key_names=self._key_names, value_name=self._value_name
        )
        res.update(self._data)
        return res

    def __ior__(self, other: Mapping[Any, Any]) -> Self:
        if not isinstance(other, abc.Mapping) or isinstance(other, Dict1DMixin):
            return NotImplemented
        self.update(other)
        return self

    def lookup(
        self: ParamDictND[tuple[Unpack[Ts]], ParamT], *key: Unpack[Ts]
    ) -> ParamT | Literal[0]:
        """Get the parameter value for the specified key, or zero if it is not found.

        Parameters
        ----------
        *key : key

        Returns
        -------
        int or float

        Raises
        ------
        LookupError
            If the ParamDictND is empty.
        TypeError
            If the key includes non-scalar(s).
        ValueError
            If the key length is not the same as that of N-dim tuple keys.

        Examples
        --------
        >>> demand = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15, ('C', 'A'): 16})
        >>> demand.lookup('A', 'B')
        10
        >>> demand.lookup('B', 'A')
        0
        """
        return DictNDMixin[tuple[Unpack[Ts]], ParamT].lookup(self, *key)

    @classmethod
    def from_series(
        cls,
        series: pd.Series[ParamValT],
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> ParamDictND[tuple[Hashable, ...], ParamValT]:
        """Create a ParamDictND from a MultiIndex pandas Series.

        Parameters
        ----------
        series : Series
            Input pandas Series with a MultiIndex whose tuples form keys and values form parameters.
        key_names : sequence of str, optional
            Dimension names for the parameter keys. If not provided, defaults to the Series'
            `index.names` (as strings) if set, or None.
        value_name : str, optional
            Name for the parameter values. If not provided, defaults to the Series' `name`
            (as str) if set, or None.

        Returns
        -------
        ParamDictND

        Raises
        ------
        ValueError
            If the Series index contains duplicate labels.
        TypeError
            If the Series does not have a MultiIndex (multi-level index).
        TypeError
            If the Series index contains non-scalar labels (any iterable except string).
        TypeError
            If the Series values are not int or float.

        See Also
        --------
        ParamDictND.from_dataframe : Create a ParamDictND from DataFrame columns.
        ParamDict1D.from_series : Create a ParamDict1D from a single-index Series.
        ParamDict1D.from_dataframe : Create a ParamDict1D from DataFrame columns.

        Examples
        --------
        >>> import pandas as pd
        >>> from opti_extensions import ParamDictND
        >>> mi = pd.MultiIndex.from_tuples(
        ...     [('Delhi', 'Seattle'), ('Delhi', 'Tokyo')],
        ...     names=['ORI', 'DES'],
        ... )
        >>> s = pd.Series([11303, 5836], index=mi, name='DIST')
        >>> ParamDictND.from_series(s)
        ParamDictND: (ORI, DES) -> DIST
        {('Delhi', 'Seattle'): 11303, ('Delhi', 'Tokyo'): 5836}
        >>> ParamDictND.from_series(s, key_names=['ORIGIN', 'DEST'], value_name='MILES')
        ParamDictND: (ORIGIN, DEST) -> MILES
        {('Delhi', 'Seattle'): 11303, ('Delhi', 'Tokyo'): 5836}
        """
        if getattr(series.index, 'nlevels', 1) <= 1:
            raise TypeError(
                'Single-level index is not supported by ParamDictND; use ParamDict1D.from_series'
            )
        if not series.empty:
            _check_all_tuples(series.index, noun='key')
            if series.index.has_duplicates:
                raise ValueError(f'{series.__class__.__name__} has duplicate index-label(s)')
        if key_names is None:
            key_names = (
                None
                if any(x is None for x in series.index.names)
                else list(map(str, series.index.names))
            )
        if value_name is None and series.name is not None:
            value_name = str(series.name)
        # pandas-stubs types Series.to_dict() keys as Hashable even on MultiIndex Series
        data = cast('dict[tuple[Hashable, ...], ParamValT]', series.to_dict())
        if any(not cls._is_valid_value_type(v) for v in data.values()):
            raise TypeError("input mapping's values should be either int or float")
        tuplelen = series.index.nlevels if data else None
        return ParamDictND._from_validated(
            data, key_names=key_names, value_name=value_name, tuplelen=tuplelen
        )

    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        key_cols: SequenceNotStr[str],
        value_col: str,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> ParamDictND[tuple[Hashable, ...], int | float]:
        """Create a ParamDictND from key columns and a value column of a pandas DataFrame.

        Parameters
        ----------
        df : DataFrame
            Input pandas DataFrame.
        key_cols : sequence of str
            Names of columns to use for parameter key tuples.
        value_col : str
            Name of column to use for parameter values.
        key_names : sequence of str, optional
            Dimension names for the parameter keys. If not provided, defaults to `key_cols`.
        value_name : str, optional
            Name for the parameter values. If not provided, defaults to `value_col`.

        Returns
        -------
        ParamDictND

        Raises
        ------
        ValueError
            If `key_cols` contains fewer than two column names.
        ValueError
            If the combination of `key_cols` contains duplicate rows.
        KeyError
            If any column in `key_cols` or `value_col` is not found in DataFrame columns.
        TypeError
            If any column in `key_cols` contains non-scalar values (any iterable except string).
        TypeError
            If `value_col` contains values that are not int or float.

        See Also
        --------
        ParamDictND.from_series : Create a ParamDictND from a MultiIndex Series.
        ParamDict1D.from_dataframe : Create a ParamDict1D from DataFrame columns.
        ParamDict1D.from_series : Create a ParamDict1D from a pandas Series.

        Examples
        --------
        >>> import pandas as pd
        >>> from opti_extensions import ParamDictND
        >>> df = pd.DataFrame(
        ...     {
        ...         'ORI': ['Delhi', 'Seattle'],
        ...         'DES': ['Seattle', 'Tokyo'],
        ...         'DIST': [11303, 7695],
        ...     }
        ... )
        >>> ParamDictND.from_dataframe(df, key_cols=('ORI', 'DES'), value_col='DIST')
        ParamDictND: (ORI, DES) -> DIST
        {('Delhi', 'Seattle'): 11303, ('Seattle', 'Tokyo'): 7695}
        >>> ParamDictND.from_dataframe(
        ...     df,
        ...     key_cols=('ORI', 'DES'),
        ...     value_col='DIST',
        ...     key_names=['ORIGIN', 'DEST'],
        ...     value_name='MILES',
        ... )
        ParamDictND: (ORIGIN, DEST) -> MILES
        {('Delhi', 'Seattle'): 11303, ('Seattle', 'Tokyo'): 7695}
        """
        cols = list(key_cols)
        if len(cols) < 2:
            raise ValueError(
                '`key_cols` should contain at least two column names for ParamDictND; '
                'use ParamDict1D.from_dataframe for a single key column'
            )
        import pandas as pd

        s = df[value_col].set_axis(pd.MultiIndex.from_frame(df[cols]))
        k_names = key_names if key_names is not None else list(map(str, cols))
        v_name = value_name if value_name is not None else value_col
        return cls.from_series(s, key_names=k_names, value_name=v_name)

    def _stat_values(
        self, stat_name: str, *pattern: Any, allow_empty_subset: bool = False
    ) -> Collection[ParamT]:
        """Return parameter values to aggregate (subset if ``pattern`` is given, else all).

        Parameters
        ----------
        stat_name : str
            Name of the statistic being calculated.
        *pattern : Any
            Optional key pattern (with wildcards) selecting a subset of values.
        allow_empty_subset : bool, default ``False``
            Whether to return an empty collection instead of raising ``StatisticsError`` when
            ``pattern`` matches no keys.

        Returns
        -------
        Collection of int or float
            Parameter values to aggregate.

        Raises
        ------
        StatisticsError
            If the ParamDict is empty, or if ``pattern`` matches no keys and
            `allow_empty_subset` is ``False``.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.
        """
        self._ensure_nonempty(stat_name)
        vals = self._subset_values(*pattern) if pattern else self.values()
        if not vals and not allow_empty_subset:
            raise statistics.StatisticsError(
                f'Cannot calculate `{stat_name}` as no keys matched the pattern'
            )
        return vals

    def sum(self, *pattern: Hashable) -> ParamT | Literal[0]:
        """Calculate the sum of all parameter values or a subset based on wildcard pattern.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        >>> demand = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15, ('C', 'A'): 16})

        Sum of all parameter values:

        >>> demand.sum()
        61

        Sum of a subset based on wildcard pattern:

        >>> demand.sum('A', '*')
        25
        >>> demand.sum('*', 'A')
        16
        """
        vals = self._stat_values('sum', *pattern, allow_empty_subset=True)
        return _sum_values(vals) if vals else 0

    def min(self, *pattern: Hashable) -> ParamT:
        """Calculate the minimum of all parameter values or a subset based on wildcard pattern.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty or no keys matched the pattern.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        >>> demand = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15, ('C', 'A'): 16})

        Minimum of all parameter values:

        >>> demand.min()
        10

        Minimum of a subset based on wildcard pattern:

        >>> demand.min('A', '*')
        10
        >>> demand.min('*', 'A')
        16
        """
        return min(self._stat_values('min', *pattern))

    def max(self, *pattern: Hashable) -> ParamT:
        """Calculate the maximum of all parameter values or a subset based on wildcard pattern.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty or no keys matched the pattern.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        >>> demand = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15, ('C', 'A'): 16})

        Maximum of all parameter values:

        >>> demand.max()
        20

        Maximum of a subset based on wildcard pattern:

        >>> demand.max('A', '*')
        15
        >>> demand.max('*', 'A')
        16
        """
        return max(self._stat_values('max', *pattern))

    def mean(self, *pattern: Hashable) -> int | float:
        """Calculate the mean of all parameter values or a subset based on wildcard pattern.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty or no keys matched the pattern.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        >>> demand = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15, ('C', 'A'): 16})

        Mean of all parameter values:

        >>> demand.mean()
        15.25

        Mean of a subset based on wildcard pattern:

        >>> demand.mean('A', '*')
        12.5
        >>> demand.mean('*', 'A')
        16
        """
        return statistics.mean(self._stat_values('mean', *pattern))

    def median(self, *pattern: Hashable) -> int | float:
        """Calculate the median of all parameter values or a subset based on wildcard pattern.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty or no keys matched the pattern.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        >>> demand = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15, ('C', 'A'): 16})

        Median of all parameter values:

        >>> demand.median()
        15.5

        Median of a subset based on wildcard pattern:

        >>> demand.median('A', '*')
        12.5
        >>> demand.median('*', 'A')
        16
        """
        return statistics.median(self._stat_values('median', *pattern))

    def median_high(self, *pattern: Hashable) -> ParamT:
        """Calculate the high median of all parameter values or a subset based on wildcard pattern.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty or no keys matched the pattern.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        >>> demand = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15, ('C', 'A'): 16})

        High median of all parameter values:

        >>> demand.median_high()
        16

        High median of a subset based on wildcard pattern:

        >>> demand.median_high('A', '*')
        15
        >>> demand.median_high('*', 'A')
        16
        """
        return statistics.median_high(self._stat_values('median_high', *pattern))

    def median_low(self, *pattern: Hashable) -> ParamT:
        """Calculate the low median of all parameter values or a subset based on wildcard pattern.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        int or float

        Raises
        ------
        StatisticsError
            If the ParamDict is empty or no keys matched the pattern.
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        >>> demand = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20, ('A', 'C'): 15, ('C', 'A'): 16})

        Low median of all parameter values:

        >>> demand.median_low()
        15

        Low median of a subset based on wildcard pattern:

        >>> demand.median_low('A', '*')
        10
        >>> demand.median_low('*', 'A')
        16
        """
        return statistics.median_low(self._stat_values('median_low', *pattern))
