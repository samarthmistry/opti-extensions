# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""ParamDict data structures."""

from __future__ import annotations

import statistics
from collections import abc
from collections.abc import Collection, Hashable, Iterable, Mapping
from typing import TYPE_CHECKING, Any, Literal

from typing_extensions import Unpack

from ._dict_mixins import Dict1DMixin, DictBaseMixin, DictNDMixin, IndexSetT
from ._index_sets import IndexSet1D, IndexSetND
from ._typing import (
    DefaultT,
    Elem1DT,
    ElemNDT,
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


class ParamDictBase(DictBaseMixin[ElemT, ParamT, IndexSetT]):
    """Base class for custom mappings to define parameters.

    Provides runtime type checks to ensure parameter values are `int` or `float`.

    Parameters
    ----------
    mapping : dict or dict-like mapping
        Input data to be encapsulated in the ParamDict.
    indexset : IndexSetBase
        Keys of mapping encapsulated in an IndexSet.

    Raises
    ------
    TypeError
        If input includes value(s) that are not int or float.
    """

    # Private attributes
    # ------------------
    # _data : dict
    #     Underlying dictionary of keys and parameter values.
    # _indexset : IndexSetBase
    #     Index-set of keys.

    __slots__ = ('_data', '_indexset')

    def __init__(self, mapping: Mapping[ElemT, ParamT], /, *, indexset: IndexSetT) -> None:
        if any(not self._is_valid_value_type(x) for x in mapping.values()):
            raise TypeError("input mapping's values should be either int or float")

        self._data: dict[ElemT, ParamT] = dict(mapping)
        """Underlying dictionary of parameter values."""
        self._indexset: IndexSetT = indexset
        """Index-set of keys."""

    @staticmethod
    def _is_valid_value_type(value: ParamT) -> bool:
        """Check if the type of a value is valid (either int or float, excluding bool) or not.

        Parameters
        ----------
        value : Any

        Returns
        -------
        bool
        """
        return isinstance(value, int | float) and not isinstance(value, bool)

    def __setitem__(self, key: ElemT, value: ParamT, /) -> None:
        # Set `self[key]` to `value`.
        if self._is_valid_value_type(value):
            try:
                if self._indexset._validate_elements([key]) and key not in self._data:
                    self._indexset._add_unique_element(key)
                    self._indexset._list.append(key)
                self._data[key] = value
            except Exception as exc:
                self._reraise_exc_from_indexset(exc)
        else:
            raise TypeError('`value` should be either int or float')

    def __delitem__(self, key: ElemT, /) -> None:
        # Remove `self[key]`.
        del self._data[key]
        self._indexset.remove(key)

    def clear(self) -> None:
        """Remove all items from the ParamDict."""
        self._data.clear()
        self._indexset.clear()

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
        if key in self._data:
            self._indexset.remove(key)
        if isinstance(default, _RAISE_KEYERROR):
            return self._data.pop(key)
        else:
            return self._data.pop(key, default)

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
        self._indexset.pop()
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
        if self._is_valid_value_type(default):
            try:
                if self._indexset._validate_elements([key]) and key not in self._data:
                    self._indexset._add_unique_element(key)
                    self._indexset._list.append(key)
                return self._data.setdefault(key, default)
            except Exception as exc:
                self._reraise_exc_from_indexset(exc)
        raise TypeError('`default` should be either int or float')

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
        if not self:
            raise statistics.StatisticsError(
                f'Cannot calculate `{stat_name}` as the ParamDict is empty'
            )


class ParamDict1D(
    ParamDictBase[Elem1DT, ParamT, IndexSet1D[Elem1DT]], Dict1DMixin[Elem1DT, ParamT]
):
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

    # Private attributes
    # ------------------
    # _indexset : IndexSet1D
    #     Index-set of 1-dim scalar keys.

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
            mapping = {}
            indexset: IndexSet1D[Elem1DT] = IndexSet1D(name=self.key_name)
            """Index-set of 1-dim scalar keys."""
        else:
            if not isinstance(mapping, abc.Mapping):
                raise TypeError('input should be a dict or dict-like mapping')
            try:
                indexset = IndexSet1D(mapping, name=self.key_name)
            except Exception as exc:
                self._reraise_exc_from_indexset(exc, caller='IndexSet1D')

        super().__init__(mapping, indexset=indexset)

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
            If the Series is empty.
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
        if series.empty:
            raise ValueError(f'{series.__class__.__name__} is empty')
        if getattr(series.index, 'nlevels', 1) > 1:
            raise TypeError(
                'MultiIndex is not supported by ParamDict1D; use ParamDictND.from_series'
            )
        IndexSet1D._check_allscalars(list(series.index))
        if series.index.has_duplicates:
            raise ValueError(f'{series.__class__.__name__} has duplicate index-label(s)')
        if key_name is None and series.index.name is not None:
            key_name = str(series.index.name)
        if value_name is None and series.name is not None:
            value_name = str(series.name)
        return ParamDict1D(
            series.to_dict(),
            key_name=key_name,
            value_name=value_name,
        )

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
            If the DataFrame is empty.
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
        if df.empty:
            raise ValueError(f'{df.__class__.__name__} is empty')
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


class ParamDictND(
    ParamDictBase[ElemNDT, ParamT, IndexSetND[ElemNDT]], DictNDMixin[ElemNDT, ParamT]
):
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

    # Private attributes
    # ------------------
    # _indexset : IndexSetND
    #     Index-set of N-dim tuple keys.

    __slots__ = ('_key_names', '_value_name')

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

        if mapping is None:
            mapping = {}
            indexset: IndexSetND[ElemNDT] = IndexSetND(names=self.key_names)
            """Index-set of N-dim tuple keys."""
        else:
            if not isinstance(mapping, abc.Mapping):
                raise TypeError('input should be a dict or dict-like mapping')
            try:
                indexset = IndexSetND(mapping, names=self.key_names)
            except Exception as exc:
                self._reraise_exc_from_indexset(exc, caller='IndexSetND')

        super().__init__(mapping, indexset=indexset)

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
            If the Series is empty.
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
        if series.empty:
            raise ValueError(f'{series.__class__.__name__} is empty')
        if getattr(series.index, 'nlevels', 1) <= 1:
            raise TypeError(
                'Single-level index is not supported by ParamDictND; use ParamDict1D.from_series'
            )
        IndexSetND._check_alltuples(list(series.index))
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
        return ParamDictND(
            series.to_dict(),
            key_names=key_names,
            value_name=value_name,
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
            If the DataFrame is empty.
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
        >>> ParamDictND.from_dataframe(df, key_cols=['ORI', 'DES'], value_col='DIST')
        ParamDictND: (ORI, DES) -> DIST
        {('Delhi', 'Seattle'): 11303, ('Seattle', 'Tokyo'): 7695}
        >>> ParamDictND.from_dataframe(
        ...     df,
        ...     key_cols=['ORI', 'DES'],
        ...     value_col='DIST',
        ...     key_names=['ORIGIN', 'DEST'],
        ...     value_name='MILES',
        ... )
        ParamDictND: (ORIGIN, DEST) -> MILES
        {('Delhi', 'Seattle'): 11303, ('Seattle', 'Tokyo'): 7695}
        """
        if df.empty:
            raise ValueError(f'{df.__class__.__name__} is empty')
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

    def _stat_values(self, stat_name: str, *pattern: Any) -> Collection[ParamT]:
        """Return parameter values to aggregate (subset if ``pattern`` is given, else all).

        Parameters
        ----------
        stat_name : str
            Name of the statistic being calculated.
        *pattern : Any
            Optional key pattern (with wildcards) selecting a subset of values.

        Returns
        -------
        Collection of int or float
            Parameter values to aggregate.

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
        """
        self._ensure_nonempty(stat_name)
        return self._subset_values(*pattern) if pattern else self.values()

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
        return _sum_values(vals) if (vals := self._stat_values('sum', *pattern)) else 0

    def min(self, *pattern: Hashable) -> ParamT | Literal[0]:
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

        Minimum of all parameter values:

        >>> demand.min()
        10

        Minimum of a subset based on wildcard pattern:

        >>> demand.min('A', '*')
        10
        >>> demand.min('*', 'A')
        16
        """
        return min(vals) if (vals := self._stat_values('min', *pattern)) else 0

    def max(self, *pattern: Hashable) -> ParamT | Literal[0]:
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

        Maximum of all parameter values:

        >>> demand.max()
        20

        Maximum of a subset based on wildcard pattern:

        >>> demand.max('A', '*')
        15
        >>> demand.max('*', 'A')
        16
        """
        return max(vals) if (vals := self._stat_values('max', *pattern)) else 0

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

        Mean of all parameter values:

        >>> demand.mean()
        15.25

        Mean of a subset based on wildcard pattern:

        >>> demand.mean('A', '*')
        12.5
        >>> demand.mean('*', 'A')
        16
        """
        return statistics.mean(vals) if (vals := self._stat_values('mean', *pattern)) else 0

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

        Median of all parameter values:

        >>> demand.median()
        15.5

        Median of a subset based on wildcard pattern:

        >>> demand.median('A', '*')
        12.5
        >>> demand.median('*', 'A')
        16
        """
        return statistics.median(vals) if (vals := self._stat_values('median', *pattern)) else 0

    def median_high(self, *pattern: Hashable) -> ParamT | Literal[0]:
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

        High median of all parameter values:

        >>> demand.median_high()
        16

        High median of a subset based on wildcard pattern:

        >>> demand.median_high('A', '*')
        15
        >>> demand.median_high('*', 'A')
        16
        """
        return (
            statistics.median_high(vals)
            if (vals := self._stat_values('median_high', *pattern))
            else 0
        )

    def median_low(self, *pattern: Hashable) -> ParamT | Literal[0]:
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

        Low median of all parameter values:

        >>> demand.median_low()
        15

        Low median of a subset based on wildcard pattern:

        >>> demand.median_low('A', '*')
        10
        >>> demand.median_low('*', 'A')
        16
        """
        return (
            statistics.median_low(vals)
            if (vals := self._stat_values('median_low', *pattern))
            else 0
        )
