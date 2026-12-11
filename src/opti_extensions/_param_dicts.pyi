# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import (
    Collection,
    Hashable,
    Iterable,
    Mapping,
    MutableMapping,
)
from typing import Any, Literal, Protocol, TypeVar, overload

import pandas as pd
from typing_extensions import Never, Self, Unpack, deprecated

from ._dict_mixins import Dict1DMixin, DictBaseMixin, DictNDMixin
from ._typing import (
    S1,
    S2,
    S3,
    S4,
    S5,
    U1,
    U2,
    U3,
    U4,
    U5,
    DefaultT,
    Elem1DT,
    Elem1DU,
    Elem2PlusT,
    Elem5DT,
    ElemNDT,
    ElemNDU,
    ElemT,
    HashableTupleT,
    ParamT,
    ParamValT,
    SequenceNotStr,
    Ts,
)

_KT_co = TypeVar('_KT_co', covariant=True)
_VT_co = TypeVar('_VT_co', covariant=True)
_ParamU = TypeVar('_ParamU', bound=int | float)
_Elem6DT = TypeVar(
    '_Elem6DT',
    bound=tuple[
        Hashable, Hashable, Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]
    ],
)
_Elem6DU = TypeVar(
    '_Elem6DU',
    bound=tuple[
        Hashable, Hashable, Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]
    ],
)

class _SupportsKeysAndGetItem(Protocol[_KT_co, _VT_co]):  # numpydoc ignore=GL08
    def keys(self) -> Iterable[_KT_co]: ...  # numpydoc ignore=GL08
    def __getitem__(self, key: Any, /) -> _VT_co: ...  # numpydoc ignore=GL08

class ParamDictBase(DictBaseMixin[ElemT, ParamT], MutableMapping[ElemT, ParamT]):
    _data: dict[ElemT, ParamT]
    def __init__(self, mapping: Mapping[ElemT, ParamT], /) -> None: ...
    @staticmethod
    def _is_valid_value_type(value: Any) -> bool: ...
    def _validate_keys(self, keys: Collection[Any]) -> None: ...
    def _on_keys_changed(self) -> None: ...
    def _check_compatible_mapping(self, other: object) -> None: ...
    def __setitem__(self, key: ElemT, value: ParamT, /) -> None: ...
    def __delitem__(self, key: ElemT, /) -> None: ...
    def clear(self) -> None: ...
    @overload
    def pop(self, key: ElemT, /) -> ParamT: ...
    @overload
    def pop(self, key: ElemT, default: ParamT, /) -> ParamT: ...
    @overload
    def pop(self, key: ElemT, default: DefaultT, /) -> ParamT | DefaultT: ...
    def popitem(self) -> tuple[ElemT, ParamT]: ...
    def setdefault(self, key: ElemT, default: ParamT, /) -> ParamT: ...
    @overload
    def update(self, other: _SupportsKeysAndGetItem[ElemT, ParamT], /) -> None: ...
    @overload
    def update(self, other: Iterable[tuple[ElemT, ParamT]], /) -> None: ...
    @overload
    def update(
        self: ParamDictBase[str, ParamT],
        other: _SupportsKeysAndGetItem[str, ParamT] | Iterable[tuple[str, ParamT]] = (),
        /,
        **kwargs: ParamT,
    ) -> None: ...
    def _ensure_nonempty(self, stat_name: str) -> None: ...

class ParamDict1D(ParamDictBase[Elem1DT, ParamT], Dict1DMixin[Elem1DT, ParamT]):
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
    def _validate_keys(self, keys: Collection[Any]) -> None: ...
    @staticmethod
    def _from_validated(
        data: dict[Elem1DU, ParamValT],
        *,
        key_name: str | None = None,
        value_name: str | None = None,
    ) -> ParamDict1D[Elem1DU, ParamValT]: ...
    def copy(self) -> ParamDict1D[Elem1DT, ParamT]: ...
    def __copy__(self) -> ParamDict1D[Elem1DT, ParamT]: ...
    @overload
    @deprecated('ParamDict1D cannot be merged with ParamDictND.', category=None)
    def __or__(self, other: ParamDictND[ElemNDU, _ParamU]) -> Never: ...
    @overload
    def __or__(self, other: Mapping[Elem1DT, ParamT]) -> ParamDict1D[Elem1DT, ParamT]: ...
    @overload
    def __or__(
        self, other: Mapping[Elem1DU, _ParamU]
    ) -> ParamDict1D[Elem1DT | Elem1DU, ParamT | _ParamU]: ...
    @overload
    @deprecated('ParamDictND cannot be merged with ParamDict1D.', category=None)
    def __ror__(self, other: ParamDictND[ElemNDU, _ParamU]) -> Never: ...  # type: ignore[misc]
    @overload
    def __ror__(self, other: Mapping[Elem1DT, ParamT]) -> ParamDict1D[Elem1DT, ParamT]: ...
    @overload
    def __ror__(
        self, other: Mapping[Elem1DU, _ParamU]
    ) -> ParamDict1D[Elem1DT | Elem1DU, ParamT | _ParamU]: ...
    def __ior__(self, other: Mapping[Elem1DT, ParamT]) -> Self: ...  # type: ignore[misc]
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

class ParamDictND(ParamDictBase[ElemNDT, ParamT], DictNDMixin[ElemNDT, ParamT]):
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
    def _validate_keys(self, keys: Collection[Any]) -> None: ...
    def _on_keys_changed(self) -> None: ...
    @staticmethod
    def _from_validated(
        data: dict[ElemNDU, ParamValT],
        *,
        key_names: SequenceNotStr[str] | None = None,
        value_name: str | None = None,
        tuplelen: int | None = None,
    ) -> ParamDictND[ElemNDU, ParamValT]: ...
    def copy(self) -> ParamDictND[ElemNDT, ParamT]: ...
    def __copy__(self) -> ParamDictND[ElemNDT, ParamT]: ...
    def __getstate__(
        self,
    ) -> tuple[dict[ElemNDT, ParamT], list[str] | None, str | None, int | None]: ...
    def __setstate__(
        self, state: tuple[dict[ElemNDT, ParamT], list[str] | None, str | None, int | None]
    ) -> None: ...
    @overload
    @deprecated('ParamDictND cannot be merged with ParamDict1D.', category=None)
    def __or__(self, other: ParamDict1D[Elem1DU, _ParamU]) -> Never: ...
    @overload
    def __or__(  # pyright: ignore[reportOverlappingOverload]
        self, other: Mapping[ElemNDT, ParamT]
    ) -> ParamDictND[ElemNDT, ParamT]: ...
    @overload
    def __or__(
        self: ParamDictND[tuple[S1, S2], ParamT],
        other: Mapping[tuple[U1, U2], _ParamU],
    ) -> ParamDictND[tuple[S1 | U1, S2 | U2], ParamT | _ParamU]: ...
    @overload
    def __or__(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        other: Mapping[tuple[U1, U2, U3], _ParamU],
    ) -> ParamDictND[tuple[S1 | U1, S2 | U2, S3 | U3], ParamT | _ParamU]: ...
    @overload
    def __or__(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        other: Mapping[tuple[U1, U2, U3, U4], _ParamU],
    ) -> ParamDictND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4], ParamT | _ParamU]: ...
    @overload
    def __or__(
        self: ParamDictND[tuple[S1, S2, S3, S4, S5], ParamT],
        other: Mapping[tuple[U1, U2, U3, U4, U5], _ParamU],
    ) -> ParamDictND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4, S5 | U5], ParamT | _ParamU]: ...
    @overload
    def __or__(
        self: ParamDictND[_Elem6DT, ParamT],
        other: Mapping[_Elem6DU, _ParamU],
    ) -> ParamDictND[tuple[Hashable, ...], ParamT | _ParamU]: ...
    @overload
    def __or__(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        other: Mapping[HashableTupleT, _ParamU],
    ) -> ParamDictND[tuple[Hashable, ...], ParamT | _ParamU]: ...
    @overload
    def __or__(
        self,
        other: ParamDictND[tuple[Hashable, ...], _ParamU],
    ) -> ParamDictND[tuple[Hashable, ...], ParamT | _ParamU]: ...
    @overload
    @deprecated('ParamDict1D cannot be merged with ParamDictND.', category=None)
    def __ror__(self, other: ParamDict1D[Elem1DU, _ParamU]) -> Never: ...  # type: ignore[misc]
    @overload
    def __ror__(  # pyright: ignore[reportOverlappingOverload]
        self, other: Mapping[ElemNDT, ParamT]
    ) -> ParamDictND[ElemNDT, ParamT]: ...
    @overload
    def __ror__(
        self: ParamDictND[tuple[S1, S2], ParamT],
        other: Mapping[tuple[U1, U2], _ParamU],
    ) -> ParamDictND[tuple[S1 | U1, S2 | U2], ParamT | _ParamU]: ...
    @overload
    def __ror__(
        self: ParamDictND[tuple[S1, S2, S3], ParamT],
        other: Mapping[tuple[U1, U2, U3], _ParamU],
    ) -> ParamDictND[tuple[S1 | U1, S2 | U2, S3 | U3], ParamT | _ParamU]: ...
    @overload
    def __ror__(
        self: ParamDictND[tuple[S1, S2, S3, S4], ParamT],
        other: Mapping[tuple[U1, U2, U3, U4], _ParamU],
    ) -> ParamDictND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4], ParamT | _ParamU]: ...
    @overload
    def __ror__(
        self: ParamDictND[tuple[S1, S2, S3, S4, S5], ParamT],
        other: Mapping[tuple[U1, U2, U3, U4, U5], _ParamU],
    ) -> ParamDictND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4, S5 | U5], ParamT | _ParamU]: ...
    @overload
    def __ror__(
        self: ParamDictND[_Elem6DT, ParamT],
        other: Mapping[_Elem6DU, _ParamU],
    ) -> ParamDictND[tuple[Hashable, ...], ParamT | _ParamU]: ...
    @overload
    def __ror__(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        other: Mapping[HashableTupleT, _ParamU],
    ) -> ParamDictND[tuple[Hashable, ...], ParamT | _ParamU]: ...
    @overload
    def __ror__(
        self,
        other: ParamDictND[tuple[Hashable, ...], _ParamU],
    ) -> ParamDictND[tuple[Hashable, ...], ParamT | _ParamU]: ...
    def __ior__(self, other: Mapping[ElemNDT, ParamT]) -> Self: ...  # type: ignore[misc]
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
    def _stat_values(
        self, stat_name: str, *pattern: Any, allow_empty_subset: bool = False
    ) -> Collection[ParamT]: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
    # Unknown-arity fallback
    @overload
    def min(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
    # Unknown-arity fallback
    @overload
    def max(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
    # Unknown-arity fallback
    @overload
    def median_high(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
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
    ) -> ParamT: ...
    # Unknown-arity fallback
    @overload
    def median_low(
        self: ParamDictND[tuple[Hashable, ...], ParamT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> ParamT: ...
