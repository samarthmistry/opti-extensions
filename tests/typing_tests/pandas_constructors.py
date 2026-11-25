# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Hashable
from typing import Any

import pandas as pd
from typing_extensions import assert_type

from opti_extensions import IndexSet1D, IndexSetND, ParamDict1D, ParamDictND
from opti_extensions._pandas_accessors import DataFrameAccessor, IndexAccessor, SeriesAccessor

# Setup test objects
s_str: pd.Series[str] = pd.Series(['A', 'B', 'C'])
s_int: pd.Series[int] = pd.Series([1, 2, 3])
s_float: pd.Series[float] = pd.Series([1.5, 2.5, 3.5])
idx_str: pd.Index[str] = pd.Index(['A', 'B', 'C'])
multi_idx: pd.MultiIndex = pd.MultiIndex.from_tuples([('A', 1), ('B', 2)])
df: pd.DataFrame = pd.DataFrame({'k': ['A', 'B'], 'k2': [1, 2], 'v': [10, 20]})

# Positive checks: IndexSet1D / IndexSetND constructors
assert_type(IndexSet1D.from_series(s_str), IndexSet1D[str])
assert_type(IndexSet1D.from_series(s_int), IndexSet1D[int])
assert_type(IndexSet1D.from_dataframe(df, column='k'), IndexSet1D[Any])
assert_type(IndexSet1D.from_index(idx_str), IndexSet1D[str])
assert_type(IndexSetND.from_dataframe(df), IndexSetND[tuple[Hashable, ...]])
assert_type(IndexSetND.from_index(multi_idx), IndexSetND[tuple[Hashable, ...]])
assert_type(
    IndexSetND.from_dataframe(df, columns=('k', 'k2')),
    IndexSetND[tuple[Hashable, Hashable]],
)
assert_type(
    IndexSetND.from_dataframe(df, columns=('a', 'b', 'c')),
    IndexSetND[tuple[Hashable, Hashable, Hashable]],
)
assert_type(
    IndexSetND.from_dataframe(df, columns=('a', 'b', 'c', 'd')),
    IndexSetND[tuple[Hashable, Hashable, Hashable, Hashable]],
)
assert_type(
    IndexSetND.from_dataframe(df, columns=('a', 'b', 'c', 'd', 'e')),
    IndexSetND[tuple[Hashable, Hashable, Hashable, Hashable, Hashable]],
)

# Positive checks: ParamDict1D / ParamDictND constructors
assert_type(ParamDict1D.from_series(s_int), ParamDict1D[Hashable, int])
assert_type(ParamDict1D.from_series(s_float), ParamDict1D[Hashable, float])
assert_type(ParamDictND.from_series(s_int), ParamDictND[tuple[Hashable, ...], int])
assert_type(ParamDictND.from_series(s_float), ParamDictND[tuple[Hashable, ...], float])
assert_type(
    ParamDict1D.from_dataframe(df, key_col='k', value_col='v'),
    ParamDict1D[Hashable, int | float],
)
assert_type(
    ParamDictND.from_dataframe(df, key_cols=['k', 'k2'], value_col='v'),
    ParamDictND[tuple[Hashable, ...], int | float],
)
assert_type(
    ParamDictND.from_dataframe(df, key_cols=('k', 'k2'), value_col='v'),
    ParamDictND[tuple[Hashable, Hashable], int | float],
)
assert_type(
    ParamDictND.from_dataframe(df, key_cols=('a', 'b', 'c'), value_col='v'),
    ParamDictND[tuple[Hashable, Hashable, Hashable], int | float],
)
assert_type(
    ParamDictND.from_dataframe(df, key_cols=('a', 'b', 'c', 'd'), value_col='v'),
    ParamDictND[tuple[Hashable, Hashable, Hashable, Hashable], int | float],
)
assert_type(
    ParamDictND.from_dataframe(df, key_cols=('a', 'b', 'c', 'd', 'e'), value_col='v'),
    ParamDictND[tuple[Hashable, Hashable, Hashable, Hashable, Hashable], int | float],
)

# Positive checks: Generic SeriesAccessor & IndexAccessor
sa_str: SeriesAccessor[str] = SeriesAccessor(s_str)
assert_type(sa_str.to_indexset(), IndexSet1D[str])
sa_float: SeriesAccessor[float] = SeriesAccessor(s_float)
assert_type(
    sa_float.to_paramdict(),
    ParamDict1D[Hashable, float] | ParamDictND[tuple[Hashable, ...], float],
)

ia_str: IndexAccessor[str] = IndexAccessor(idx_str)
assert_type(ia_str.to_indexset(), IndexSet1D[str])

ia_multi: IndexAccessor[tuple[Hashable, ...]] = IndexAccessor(multi_idx)
assert_type(ia_multi.to_indexset(), IndexSetND[tuple[Hashable, ...]])

ia_df_idx: IndexAccessor[Any] = IndexAccessor(df.index)
assert_type(ia_df_idx.to_indexset(), IndexSet1D[Any])

df_acc: DataFrameAccessor = DataFrameAccessor(df)
assert_type(df_acc.to_indexset(), IndexSet1D[Hashable] | IndexSetND[tuple[Hashable, ...]])
assert_type(
    df_acc.to_paramdict(),
    ParamDict1D[Hashable, int | float] | ParamDictND[tuple[Hashable, ...], int | float],
)

# Negative checks: Wrong argument types & bare-str sequence guard
IndexSet1D.from_series(df)  # type: ignore[call-overload]
IndexSet1D.from_index(df)  # type: ignore[call-overload]
IndexSetND.from_dataframe(s_str)  # type: ignore[call-overload]
IndexSetND.from_dataframe(df, columns=123)  # type: ignore[call-overload]
IndexSetND.from_dataframe(df, columns='ab')  # type: ignore[call-overload]
IndexSetND.from_dataframe(df, names='ab')  # type: ignore[call-overload]
ParamDict1D.from_dataframe(df, key_col=123, value_col='v')  # type: ignore[arg-type]
ParamDictND.from_dataframe(df, key_cols=123, value_col='v')  # type: ignore[call-overload]
ParamDictND.from_dataframe(df, key_cols='ab', value_col='v')  # type: ignore[call-overload]
ParamDictND.from_dataframe(df, key_cols=['k', 'k2'], value_col='v', key_names='ab')  # type: ignore[call-overload]


# Negative checks: 0-tuple and 1-tuple guards on from_dataframe
def _check() -> bool:
    return True


if _check():
    IndexSetND.from_dataframe(df, columns=())  # type: ignore[deprecated]
if _check():
    IndexSetND.from_dataframe(df, columns=('k',))  # type: ignore[deprecated]
if _check():
    ParamDictND.from_dataframe(df, key_cols=(), value_col='v')  # type: ignore[deprecated]
if _check():
    ParamDictND.from_dataframe(df, key_cols=('k',), value_col='v')  # type: ignore[deprecated]
