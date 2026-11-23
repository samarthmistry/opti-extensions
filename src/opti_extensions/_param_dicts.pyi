# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Collection, Hashable, Mapping
from typing import Any, Literal, overload

import pandas as pd
from typing_extensions import Never, Unpack, deprecated

from ._dict_mixins import Dict1DMixin, DictBaseMixin, DictNDMixin, IndexSetT
from ._index_sets import IndexSet1D, IndexSetND
from ._typing import (
    S1,
    S2,
    S3,
    S4,
    DefaultT,
    Elem1DT,
    Elem2PlusT,
    Elem5DT,
    ElemNDT,
    ElemT,
    HashableTupleT,
    ParamT,
    ParamValT,
    SequenceNotStr,
    Ts,
)

class ParamDictBase(DictBaseMixin[ElemT, ParamT, IndexSetT]):
    _data: dict[ElemT, ParamT]
    _indexset: IndexSetT
    def __init__(self, mapping: Mapping[ElemT, ParamT], /, *, indexset: IndexSetT) -> None: ...
    @staticmethod
    def _is_valid_value_type(value: ParamT) -> bool: ...
    def __setitem__(self, key: ElemT, value: ParamT, /) -> None: ...
    def __delitem__(self, key: ElemT, /) -> None: ...
    def clear(self) -> None: ...
    @overload
    def pop(self, key: ElemT, /) -> ParamT: ...
    @overload
    def pop(self, key: ElemT, default: DefaultT, /) -> ParamT | DefaultT: ...
    def popitem(self) -> tuple[ElemT, ParamT]: ...
    def setdefault(self, key: ElemT, default: ParamT, /) -> ParamT: ...
    def _ensure_nonempty(self, stat_name: str) -> None: ...

class ParamDict1D(
    ParamDictBase[Elem1DT, ParamT, IndexSet1D[Elem1DT]], Dict1DMixin[Elem1DT, ParamT]
):
    @overload
    def __init__(
        self,
        mapping: None = None,
        /,
        *,
        key_name: str | None = None,
        value_name: str | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self,
        mapping: Mapping[Elem1DT, ParamT],
        /,
        *,
        key_name: str | None = None,
        value_name: str | None = None,
    ) -> None: ...
    def lookup(self, key: Elem1DT) -> ParamT | Literal[0]: ...
    @classmethod
    def from_series(
        cls,
        series: pd.Series[ParamValT],
        *,
        key_name: str | None = None,
        value_name: str | None = None,
    ) -> ParamDict1D[Hashable, ParamValT]: ...
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        key_col: str,
        value_col: str,
        key_name: str | None = None,
        value_name: str | None = None,
    ) -> ParamDict1D[Hashable, int | float]: ...
    def sum(self) -> ParamT: ...
    def min(self) -> ParamT: ...
    def max(self) -> ParamT: ...
    def mean(self) -> int | float: ...
    def median(self) -> int | float: ...
    def median_high(self) -> ParamT: ...
    def median_low(self) -> ParamT: ...

class ParamDictND(
    ParamDictBase[ElemNDT, ParamT, IndexSetND[ElemNDT]], DictNDMixin[ElemNDT, ParamT]
):
    @overload
    def __init__(
        self,
        mapping: None = None,
        /,
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: ParamDictND[Elem2PlusT, ParamValT],
        mapping: Mapping[Elem2PlusT, ParamValT],
        /,
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> None: ...
    @overload
    @deprecated(
        'ParamDictND requires tuple keys of length >= 2; use ParamDict1D for 1-dim keys.',
        category=None,
    )
    def __init__(
        self: ParamDictND[tuple[()], ParamValT],
        mapping: Mapping[tuple[()], ParamValT],
        /,
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> None: ...
    @overload
    @deprecated(
        'ParamDictND requires tuple keys of length >= 2; use ParamDict1D for 1-dim keys.',
        category=None,
    )
    def __init__(
        self: ParamDictND[tuple[S1], ParamValT],
        mapping: Mapping[tuple[S1], ParamValT],
        /,
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: ParamDictND[HashableTupleT, ParamValT],
        mapping: Mapping[HashableTupleT, ParamValT],
        /,
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> None: ...
    def lookup(
        self: ParamDictND[tuple[Unpack[Ts]], ParamT], *key: Unpack[Ts]
    ) -> ParamT | Literal[0]: ...
    @classmethod
    def from_series(
        cls,
        series: pd.Series[ParamValT],
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> ParamDictND[tuple[Hashable, ...], ParamValT]: ...
    @overload
    @classmethod
    @deprecated(
        'ParamDictND requires at least two key columns; use ParamDict1D for 1-dim keys.',
        category=None,
    )
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        key_cols: tuple[()] | tuple[str],
        value_col: str,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> Never: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        key_cols: tuple[str, str],
        value_col: str,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> ParamDictND[tuple[Hashable, Hashable], int | float]: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        key_cols: tuple[str, str, str],
        value_col: str,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> ParamDictND[tuple[Hashable, Hashable, Hashable], int | float]: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        key_cols: tuple[str, str, str, str],
        value_col: str,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> ParamDictND[tuple[Hashable, Hashable, Hashable, Hashable], int | float]: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        key_cols: tuple[str, str, str, str, str],
        value_col: str,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> ParamDictND[tuple[Hashable, Hashable, Hashable, Hashable, Hashable], int | float]: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        key_cols: SequenceNotStr[str],
        value_col: str,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
    ) -> ParamDictND[tuple[Hashable, ...], int | float]: ...
    def _stat_values(self, stat_name: str, *pattern: Any) -> Collection[ParamT]: ...
    @overload
    def sum(self) -> ParamT: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D sum overloads
    @overload
    def sum(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D sum overloads
    @overload
    def sum(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D sum overloads
    @overload
    def sum(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    # 5D+ fallback
    @overload
    def sum(
        self: ParamDictND[Elem5DT, ParamT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
    # Unknown-arity fallback
    @overload
    def sum(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
    @overload
    def min(self) -> ParamT: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def min(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D min overloads
    @overload
    def min(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def min(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D min overloads
    @overload
    def min(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def min(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D min overloads
    @overload
    def min(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    # 5D+ fallback
    @overload
    def min(
        self: ParamDictND[Elem5DT, ParamT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
    # Unknown-arity fallback
    @overload
    def min(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
    @overload
    def max(self) -> ParamT: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def max(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D max overloads
    @overload
    def max(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def max(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D max overloads
    @overload
    def max(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def max(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D max overloads
    @overload
    def max(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    # 5D+ fallback
    @overload
    def max(
        self: ParamDictND[Elem5DT, ParamT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
    # Unknown-arity fallback
    @overload
    def max(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
    @overload
    def mean(self) -> int | float: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def mean(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D mean overloads
    @overload
    def mean(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> int | float: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def mean(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D mean overloads
    @overload
    def mean(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> int | float: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def mean(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D mean overloads
    @overload
    def mean(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> int | float: ...
    # 5D+ fallback
    @overload
    def mean(
        self: ParamDictND[Elem5DT, ParamT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> int | float: ...
    # Unknown-arity fallback
    @overload
    def mean(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> int | float: ...
    @overload
    def median(self) -> int | float: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def median(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D median overloads
    @overload
    def median(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> int | float: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def median(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D median overloads
    @overload
    def median(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> int | float: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def median(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D median overloads
    @overload
    def median(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> int | float: ...
    # 5D+ fallback
    @overload
    def median(
        self: ParamDictND[Elem5DT, ParamT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> int | float: ...
    # Unknown-arity fallback
    @overload
    def median(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> int | float: ...
    @overload
    def median_high(self) -> ParamT: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def median_high(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D median_high overloads
    @overload
    def median_high(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def median_high(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D median_high overloads
    @overload
    def median_high(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def median_high(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D median_high overloads
    @overload
    def median_high(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    # 5D+ fallback
    @overload
    def median_high(
        self: ParamDictND[Elem5DT, ParamT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
    # Unknown-arity fallback
    @overload
    def median_high(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
    @overload
    def median_low(self) -> ParamT: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def median_low(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D median_low overloads
    @overload
    def median_low(
        self: ParamDictND[tuple[S1, S2], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def median_low(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D median_low overloads
    @overload
    def median_low(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def median_low(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D median_low overloads
    @overload
    def median_low(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> ParamT | Literal[0]: ...
    # 5D+ fallback
    @overload
    def median_low(
        self: ParamDictND[Elem5DT, ParamT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
    # Unknown-arity fallback
    @overload
    def median_low(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> ParamT | Literal[0]: ...
