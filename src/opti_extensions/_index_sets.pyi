# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections import defaultdict
from collections.abc import (
    Callable,
    Hashable,
    Iterable,
    Iterator,
    MutableSequence,
    Sequence,
)
from typing import Any, Literal, SupportsIndex, TypeAlias, TypeVar, overload

import pandas as pd
from typing_extensions import Never, Self, Unpack, deprecated, override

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
    Elem1DT,
    Elem1DU,
    Elem2PlusT,
    Elem5DT,
    Elem5DU,
    ElemNDT,
    ElemNDU,
    ElemT,
    HashableTupleT,
    MinimalRepresentationPrinter,
    PdScalarT,
    SequenceNotStr,
    SupportsRichComparison,
    SupportsRichComparisonHashableT,
    SupportsRichComparisonT,
    SupportsRichComparisonTupleT,
)

IndexGroup: TypeAlias = defaultdict[tuple[Hashable, ...], list[ElemT]]
_Tuple2Plus: TypeAlias = tuple[Hashable, Hashable, Unpack[tuple[Hashable, ...]]]
_Tuple3Plus: TypeAlias = tuple[Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]]
_Tuple4Plus: TypeAlias = tuple[Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]]
_Tuple5Plus: TypeAlias = tuple[
    Hashable, Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]
]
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

class IndexSetBase(MutableSequence[ElemT]):
    _list: list[ElemT]
    _set: set[ElemT]
    def __init__(self, elems: list[ElemT] | None = None) -> None: ...
    def __repr__(self) -> str: ...
    def _ensure_no_duplicates(self, elems: list[ElemT]) -> set[ElemT]: ...
    def _ensure_unique_element(self, elem: ElemT) -> None: ...
    def _add_unique_element(self, elem: ElemT) -> None: ...
    def _intersection_list(self, *others: Iterable[object]) -> list[ElemT]: ...
    def _difference_list(self, *others: Iterable[object]) -> list[ElemT]: ...
    def _union_list(self, *others: Iterable[Any]) -> list[Any]: ...
    def _symmetric_difference_list(self, other: Iterable[Any]) -> list[Any]: ...
    def _validate_elements(self, elems: list[ElemT]) -> bool: ...
    def _remove_elements(self, elems: list[ElemT]) -> None: ...
    def __eq__(self, other: object, /) -> bool: ...
    def __ne__(self, other: object, /) -> bool: ...
    def _concat_list(self, other: Iterable[Any]) -> list[Any]: ...
    def _extend_validated(self, new: list[ElemT]) -> None: ...
    @override
    def __iadd__(self, other: Iterable[ElemT], /) -> Self: ...
    @overload
    def __getitem__(self, index: SupportsIndex, /) -> ElemT: ...
    @overload
    def __getitem__(self, index: slice, /) -> list[ElemT]: ...
    def _setitem_idx(self, index: SupportsIndex, elem: ElemT, /) -> None: ...
    def _setitem_slice(self, index: slice, elem: Iterable[ElemT], /) -> None: ...
    @overload
    def __setitem__(self, index: SupportsIndex, elem: ElemT, /) -> None: ...
    @overload
    def __setitem__(self, index: slice, elem: Iterable[ElemT], /) -> None: ...
    @override
    def __delitem__(self, index: SupportsIndex | slice, /) -> None: ...
    @override
    def __contains__(self, elem: object, /) -> bool: ...
    @override
    def __iter__(self) -> Iterator[ElemT]: ...
    @override
    def __reversed__(self) -> Iterator[ElemT]: ...
    @override
    def __len__(self) -> int: ...
    @override
    def count(self, value: object, /) -> int: ...
    @override
    def index(self, elem: ElemT, start: SupportsIndex = 0, end: SupportsIndex = ..., /) -> int: ...
    @override
    def append(self, elem: ElemT, /) -> None: ...
    @override
    def extend(self, elems: Iterable[ElemT], /) -> None: ...
    @override
    def insert(self, index: SupportsIndex, elem: ElemT, /) -> None: ...
    @override
    def remove(self, elem: ElemT, /) -> None: ...
    @override
    def pop(self, index: SupportsIndex = -1, /) -> ElemT: ...
    @override
    def clear(self) -> None: ...
    @overload
    def sort(
        self: IndexSetBase[SupportsRichComparisonT],
        *,
        key: None = None,
        reverse: bool = False,
    ) -> None: ...
    @overload
    def sort(
        self,
        *,
        key: Callable[[ElemT], SupportsRichComparison],
        reverse: bool = False,
    ) -> None: ...
    def _sort_impl(
        self,
        *,
        key: Callable[[ElemT], SupportsRichComparison] | None = None,
        reverse: bool = False,
    ) -> None: ...
    @override
    def reverse(self) -> None: ...
    def isdisjoint(self, other: Iterable[object]) -> bool: ...

class IndexSet1D(IndexSetBase[Elem1DT]):
    _name: str | None
    def __init__(
        self, iterable: Iterable[Elem1DT] | None = None, /, *, name: str | None = None
    ) -> None: ...
    @property
    def name(self) -> str | None: ...
    @name.setter
    def name(self, value: str | None) -> None: ...
    def _get_repr_header(self) -> str: ...
    def __repr__(self) -> str: ...
    def _repr_pretty_(self, p: MinimalRepresentationPrinter, cycle: bool) -> None: ...
    @overload
    @classmethod
    def from_series(
        cls,
        series: pd.Series[PdScalarT],
        *,
        name: str | None = None,
    ) -> IndexSet1D[PdScalarT]: ...
    @overload
    @classmethod
    def from_series(
        cls,
        series: pd.Series[Any],
        *,
        name: str | None = None,
    ) -> IndexSet1D[Any]: ...
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        column: str,
        name: str | None = None,
    ) -> IndexSet1D[Any]: ...
    @overload
    @classmethod
    def from_index(
        cls,
        index: pd.Index[PdScalarT],
        *,
        name: str | None = None,
    ) -> IndexSet1D[PdScalarT]: ...
    @overload
    @classmethod
    def from_index(
        cls,
        index: pd.Index[Any],
        *,
        name: str | None = None,
    ) -> IndexSet1D[Any]: ...
    @staticmethod
    def _from_validated(
        elems: list[Elem1DU],
        elem_set: set[Elem1DU],
        *,
        name: str | None = None,
    ) -> IndexSet1D[Elem1DU]: ...
    def copy(self) -> IndexSet1D[Elem1DT]: ...
    def __copy__(self) -> IndexSet1D[Elem1DT]: ...
    @staticmethod
    def _check_allscalars(elems: list[Any]) -> None: ...
    @override
    def _validate_elements(self, elems: list[Elem1DT]) -> bool: ...
    def __lt__(self, other: IndexSet1D[Elem1DU], /) -> bool: ...
    def __le__(self, other: IndexSet1D[Elem1DU], /) -> bool: ...
    def __gt__(self, other: IndexSet1D[Elem1DU], /) -> bool: ...
    def __ge__(self, other: IndexSet1D[Elem1DU], /) -> bool: ...
    def __add__(self, other: Iterable[Elem1DU], /) -> IndexSet1D[Elem1DT | Elem1DU]: ...
    def intersection(self, *others: Iterable[object]) -> IndexSet1D[Elem1DT]: ...
    def union(self, *others: Iterable[Elem1DU]) -> IndexSet1D[Elem1DT | Elem1DU]: ...
    def difference(self, *others: Iterable[object]) -> IndexSet1D[Elem1DT]: ...
    def symmetric_difference(self, other: Iterable[Elem1DU]) -> IndexSet1D[Elem1DT | Elem1DU]: ...
    def __and__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT]: ...
    def __iand__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT]: ...
    @overload
    def __or__(self, other: IndexSet1D[Elem1DT]) -> IndexSet1D[Elem1DT]: ...
    @overload
    def __or__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT | Elem1DU]: ...
    def __ior__(self, other: IndexSet1D[Elem1DT]) -> IndexSet1D[Elem1DT]: ...  # type: ignore[misc]
    def __sub__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT]: ...
    def __isub__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT]: ...
    @overload
    def __xor__(self, other: IndexSet1D[Elem1DT]) -> IndexSet1D[Elem1DT]: ...
    @overload
    def __xor__(self, other: IndexSet1D[Elem1DU]) -> IndexSet1D[Elem1DT | Elem1DU]: ...
    def __ixor__(self, other: IndexSet1D[Elem1DT]) -> IndexSet1D[Elem1DT]: ...  # type: ignore[misc]
    @overload
    def sort(
        self: IndexSet1D[SupportsRichComparisonHashableT],
        *,
        key: None = None,
        reverse: bool = False,
    ) -> None: ...
    @overload
    def sort(
        self,
        *,
        key: Callable[[Elem1DT], SupportsRichComparison],
        reverse: bool = False,
    ) -> None: ...

class IndexSetND(IndexSetBase[ElemNDT]):
    _names: list[str] | None
    _index_groups: dict[tuple[int, ...], IndexGroup[ElemNDT]]
    _tuplelen: int | None
    @overload
    def __init__(self, /, *, names: SequenceNotStr[str] | None = None) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[Elem2PlusT],
        iterable: Iterable[Elem2PlusT],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    @deprecated(
        'IndexSetND requires tuples of length >= 2; use IndexSet1D for 1-dim elements.',
        category=None,
    )
    def __init__(
        self: IndexSetND[tuple[()]],
        iterable: Iterable[tuple[()]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    @deprecated(
        'IndexSetND requires tuples of length >= 2; use IndexSet1D for 1-dim elements.',
        category=None,
    )
    def __init__(
        self: IndexSetND[tuple[S1]],
        iterable: Iterable[tuple[S1]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[HashableTupleT],
        iterable: Iterable[HashableTupleT],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, ...]],
        iterable: Iterable[SequenceNotStr[S1]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2]],
        iterable1: IndexSet1D[S1],
        iterable2: IndexSet1D[S2],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3]],
        iterable1: IndexSet1D[S1],
        iterable2: IndexSet1D[S2],
        iterable3: IndexSet1D[S3],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        iterable1: IndexSet1D[S1],
        iterable2: IndexSet1D[S2],
        iterable3: IndexSet1D[S3],
        iterable4: IndexSet1D[S4],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: IndexSet1D[S1],
        iterable2: IndexSet1D[S2],
        iterable3: IndexSet1D[S3],
        iterable4: IndexSet1D[S4],
        iterable5: IndexSet1D[S5],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: IndexSetND[tuple[Hashable, ...]],
        iterable2: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: IndexSetND[tuple[Hashable, ...]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: IndexSetND[tuple[Hashable, ...]],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: IndexSetND[tuple[Hashable, ...]],
        iterable3: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: IndexSetND[tuple[Hashable, ...]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: IndexSetND[tuple[Hashable, ...]],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: IndexSetND[tuple[Hashable, ...]],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: IndexSetND[tuple[Hashable, ...]],
        iterable4: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: IndexSetND[tuple[Hashable, ...]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: IndexSetND[tuple[Hashable, ...]],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        iterable5: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: IndexSetND[tuple[Hashable, ...]],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        iterable5: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: IndexSetND[tuple[Hashable, ...]],
        iterable4: Iterable[Hashable],
        iterable5: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: IndexSetND[tuple[Hashable, ...]],
        iterable5: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        iterable5: IndexSetND[tuple[Hashable, ...]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple5Plus],
        iterable2: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple4Plus],
        iterable2: Iterable[_Tuple2Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple3Plus],
        iterable2: Iterable[_Tuple3Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple2Plus],
        iterable2: Iterable[_Tuple4Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[_Tuple5Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple4Plus],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[_Tuple4Plus],
        iterable3: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[_Tuple4Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple3Plus],
        iterable2: Iterable[_Tuple2Plus],
        iterable3: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple3Plus],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[_Tuple2Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple2Plus],
        iterable2: Iterable[_Tuple3Plus],
        iterable3: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple2Plus],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[_Tuple3Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[_Tuple3Plus],
        iterable3: Iterable[_Tuple2Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[_Tuple2Plus],
        iterable3: Iterable[_Tuple3Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple2Plus],
        iterable2: Iterable[_Tuple2Plus],
        iterable3: Iterable[_Tuple2Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple3Plus],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[_Tuple3Plus],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[_Tuple3Plus],
        iterable4: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[_Tuple3Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple2Plus],
        iterable2: Iterable[_Tuple2Plus],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple2Plus],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[_Tuple2Plus],
        iterable4: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple2Plus],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[_Tuple2Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[_Tuple2Plus],
        iterable3: Iterable[_Tuple2Plus],
        iterable4: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[_Tuple2Plus],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[_Tuple2Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[_Tuple2Plus],
        iterable4: Iterable[_Tuple2Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[_Tuple2Plus],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        iterable5: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[_Tuple2Plus],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        iterable5: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[_Tuple2Plus],
        iterable4: Iterable[Hashable],
        iterable5: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[_Tuple2Plus],
        iterable5: Iterable[Hashable],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        iterable5: Iterable[_Tuple2Plus],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[tuple[S1, S2, S3, S4]],
        iterable2: Iterable[S5],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[tuple[S1, S2, S3]],
        iterable2: Iterable[tuple[S4, S5]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[tuple[S1, S2, S3]],
        iterable2: Iterable[S4],
        iterable3: Iterable[S5],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[tuple[S1, S2]],
        iterable2: Iterable[tuple[S3, S4, S5]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[tuple[S1, S2]],
        iterable2: Iterable[tuple[S3, S4]],
        iterable3: Iterable[S5],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[tuple[S1, S2]],
        iterable2: Iterable[S3],
        iterable3: Iterable[tuple[S4, S5]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[tuple[S1, S2]],
        iterable2: Iterable[S3],
        iterable3: Iterable[S4],
        iterable4: Iterable[S5],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[S1],
        iterable2: Iterable[tuple[S2, S3, S4, S5]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[S1],
        iterable2: Iterable[tuple[S2, S3, S4]],
        iterable3: Iterable[S5],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[S1],
        iterable2: Iterable[tuple[S2, S3]],
        iterable3: Iterable[tuple[S4, S5]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[S1],
        iterable2: Iterable[tuple[S2, S3]],
        iterable3: Iterable[S4],
        iterable4: Iterable[S5],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[S1],
        iterable2: Iterable[S2],
        iterable3: Iterable[tuple[S3, S4, S5]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[S1],
        iterable2: Iterable[S2],
        iterable3: Iterable[tuple[S3, S4]],
        iterable4: Iterable[S5],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[S1],
        iterable2: Iterable[S2],
        iterable3: Iterable[S3],
        iterable4: Iterable[tuple[S4, S5]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        iterable1: Iterable[S1],
        iterable2: Iterable[S2],
        iterable3: Iterable[S3],
        iterable4: Iterable[S4],
        iterable5: Iterable[S5],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        iterable1: Iterable[tuple[S1, S2, S3]],
        iterable2: Iterable[S4],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        iterable1: Iterable[tuple[S1, S2]],
        iterable2: Iterable[tuple[S3, S4]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        iterable1: Iterable[tuple[S1, S2]],
        iterable2: Iterable[S3],
        iterable3: Iterable[S4],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        iterable1: Iterable[S1],
        iterable2: Iterable[tuple[S2, S3, S4]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        iterable1: Iterable[S1],
        iterable2: Iterable[tuple[S2, S3]],
        iterable3: Iterable[S4],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        iterable1: Iterable[S1],
        iterable2: Iterable[S2],
        iterable3: Iterable[tuple[S3, S4]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        iterable1: Iterable[S1],
        iterable2: Iterable[S2],
        iterable3: Iterable[S3],
        iterable4: Iterable[S4],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3]],
        iterable1: Iterable[tuple[S1, S2]],
        iterable2: Iterable[S3],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3]],
        iterable1: Iterable[S1],
        iterable2: Iterable[tuple[S2, S3]],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2, S3]],
        iterable1: Iterable[S1],
        iterable2: Iterable[S2],
        iterable3: Iterable[S3],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[S1, S2]],
        iterable1: Iterable[S1],
        iterable2: Iterable[S2],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @overload
    def __init__(
        self: IndexSetND[tuple[Hashable, ...]],
        iterable1: Iterable[Hashable],
        iterable2: Iterable[Hashable],
        iterable3: Iterable[Hashable],
        iterable4: Iterable[Hashable],
        iterable5: Iterable[Hashable],
        iterable6: Iterable[Hashable],
        /,
        *iterables: Iterable[Hashable],
        names: SequenceNotStr[str] | None = None,
    ) -> None: ...
    @property
    def names(self) -> Sequence[str] | None: ...
    @names.setter
    def names(self, value: SequenceNotStr[str] | None) -> None: ...
    def _get_repr_header(self) -> str: ...
    def __repr__(self) -> str: ...
    def _repr_pretty_(self, p: MinimalRepresentationPrinter, cycle: bool) -> None: ...
    @overload
    @classmethod
    @deprecated(
        'IndexSetND requires at least two columns; use IndexSet1D for 1-dim elements.',
        category=None,
    )
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        columns: tuple[()] | tuple[str],
        names: SequenceNotStr[str] | None = None,
    ) -> Never: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        columns: tuple[str, str],
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, Hashable]]: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        columns: tuple[str, str, str],
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, Hashable, Hashable]]: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        columns: tuple[str, str, str, str],
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, Hashable, Hashable, Hashable]]: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        columns: tuple[str, str, str, str, str],
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, Hashable, Hashable, Hashable, Hashable]]: ...
    @overload
    @classmethod
    def from_dataframe(
        cls,
        df: pd.DataFrame,
        *,
        columns: SequenceNotStr[str] | None = None,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @classmethod
    def from_index(
        cls,
        index: pd.MultiIndex,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @staticmethod
    def _from_validated(
        elems: list[ElemNDU],
        elem_set: set[ElemNDU],
        *,
        names: SequenceNotStr[str] | None = None,
        tuplelen: int | None = None,
    ) -> IndexSetND[ElemNDU]: ...
    def copy(self) -> IndexSetND[ElemNDT]: ...
    def __copy__(self) -> IndexSetND[ElemNDT]: ...
    def __getstate__(self) -> tuple[list[ElemNDT], set[ElemNDT], list[str] | None, int | None]: ...
    def __setstate__(
        self, state: tuple[list[ElemNDT], set[ElemNDT], list[str] | None, int | None]
    ) -> None: ...
    def _check_compatible_nd(self, other: IndexSetND[Any]) -> None: ...
    @overload
    def __lt__(self, other: IndexSetND[ElemNDT], /) -> bool: ...
    @overload
    def __lt__(self: IndexSetND[tuple[S1, S2]], other: IndexSetND[tuple[U1, U2]], /) -> bool: ...
    @overload
    def __lt__(
        self: IndexSetND[tuple[S1, S2, S3]], other: IndexSetND[tuple[U1, U2, U3]], /
    ) -> bool: ...
    @overload
    def __lt__(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: IndexSetND[tuple[U1, U2, U3, U4]], /
    ) -> bool: ...
    @overload
    def __lt__(self: IndexSetND[Elem5DT], other: IndexSetND[Elem5DU], /) -> bool: ...
    @overload
    def __lt__(
        self: IndexSetND[tuple[Hashable, ...]], other: IndexSetND[HashableTupleT], /
    ) -> bool: ...
    @overload
    def __lt__(self, other: IndexSetND[tuple[Hashable, ...]], /) -> bool: ...
    @overload
    def __le__(self, other: IndexSetND[ElemNDT], /) -> bool: ...
    @overload
    def __le__(
        self: IndexSetND[tuple[S1, S2]],
        other: IndexSetND[tuple[U1, U2]] | tuple[IndexSet1D[U1], IndexSet1D[U2]],
        /,
    ) -> bool: ...
    @overload
    def __le__(
        self: IndexSetND[tuple[S1, S2, S3]],
        other: (
            IndexSetND[tuple[U1, U2, U3]] | tuple[IndexSet1D[U1], IndexSet1D[U2], IndexSet1D[U3]]
        ),
        /,
    ) -> bool: ...
    @overload
    def __le__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        other: (
            IndexSetND[tuple[U1, U2, U3, U4]]
            | tuple[IndexSet1D[U1], IndexSet1D[U2], IndexSet1D[U3], IndexSet1D[U4]]
        ),
        /,
    ) -> bool: ...
    @overload
    def __le__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        other: (
            IndexSetND[tuple[U1, U2, U3, U4, U5]]
            | tuple[IndexSet1D[U1], IndexSet1D[U2], IndexSet1D[U3], IndexSet1D[U4], IndexSet1D[U5]]
        ),
        /,
    ) -> bool: ...
    @overload
    def __le__(
        self: IndexSetND[_Elem6DT],
        other: IndexSetND[_Elem6DU] | tuple[IndexSet1D[Any], ...],
        /,
    ) -> bool: ...
    @overload
    def __le__(
        self: IndexSetND[tuple[Hashable, ...]],
        other: IndexSetND[HashableTupleT] | tuple[IndexSet1D[Any], ...],
        /,
    ) -> bool: ...
    @overload
    def __le__(self, other: IndexSetND[tuple[Hashable, ...]], /) -> bool: ...
    @overload
    def __gt__(self, other: IndexSetND[ElemNDT], /) -> bool: ...
    @overload
    def __gt__(self: IndexSetND[tuple[S1, S2]], other: IndexSetND[tuple[U1, U2]], /) -> bool: ...
    @overload
    def __gt__(
        self: IndexSetND[tuple[S1, S2, S3]], other: IndexSetND[tuple[U1, U2, U3]], /
    ) -> bool: ...
    @overload
    def __gt__(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: IndexSetND[tuple[U1, U2, U3, U4]], /
    ) -> bool: ...
    @overload
    def __gt__(self: IndexSetND[Elem5DT], other: IndexSetND[Elem5DU], /) -> bool: ...
    @overload
    def __gt__(
        self: IndexSetND[tuple[Hashable, ...]], other: IndexSetND[HashableTupleT], /
    ) -> bool: ...
    @overload
    def __gt__(self, other: IndexSetND[tuple[Hashable, ...]], /) -> bool: ...
    @overload
    def __ge__(self, other: IndexSetND[ElemNDT], /) -> bool: ...
    @overload
    def __ge__(self: IndexSetND[tuple[S1, S2]], other: IndexSetND[tuple[U1, U2]], /) -> bool: ...
    @overload
    def __ge__(
        self: IndexSetND[tuple[S1, S2, S3]], other: IndexSetND[tuple[U1, U2, U3]], /
    ) -> bool: ...
    @overload
    def __ge__(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: IndexSetND[tuple[U1, U2, U3, U4]], /
    ) -> bool: ...
    @overload
    def __ge__(self: IndexSetND[Elem5DT], other: IndexSetND[Elem5DU], /) -> bool: ...
    @overload
    def __ge__(
        self: IndexSetND[tuple[Hashable, ...]], other: IndexSetND[HashableTupleT], /
    ) -> bool: ...
    @overload
    def __ge__(self, other: IndexSetND[tuple[Hashable, ...]], /) -> bool: ...
    @staticmethod
    def _flatten(iterable: Iterable[Any]) -> Iterable[Any]: ...
    @staticmethod
    def _check_alltuples(elems: list[Any]) -> None: ...
    @staticmethod
    def _check_tuplelen(elems: list[ElemNDT]) -> int: ...
    @override
    def _validate_elements(self, elems: list[ElemNDT]) -> bool: ...
    @override
    def _ensure_no_duplicates(self, elems: list[ElemNDT]) -> set[ElemNDT]: ...
    @override
    def _add_unique_element(self, elem: ElemNDT) -> None: ...
    def _reset_cache_and_tuplelen(self) -> None: ...
    @override
    def _remove_elements(self, elems: list[ElemNDT]) -> None: ...
    @override
    def clear(self) -> None: ...
    @overload
    def sort(
        self: IndexSetND[SupportsRichComparisonTupleT],
        *,
        key: None = None,
        reverse: bool = False,
    ) -> None: ...
    @overload
    def sort(
        self,
        *,
        key: Callable[[ElemNDT], SupportsRichComparison],
        reverse: bool = False,
    ) -> None: ...
    @override
    def reverse(self) -> None: ...
    @overload
    def __add__(  # pyright: ignore[reportOverlappingOverload]
        self, other: Iterable[ElemNDT], /
    ) -> IndexSetND[ElemNDT]: ...
    @overload
    def __add__(
        self: IndexSetND[tuple[S1, S2]], other: Iterable[tuple[U1, U2]], /
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2]]: ...
    @overload
    def __add__(
        self: IndexSetND[tuple[S1, S2, S3]], other: Iterable[tuple[U1, U2, U3]], /
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3]]: ...
    @overload
    def __add__(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: Iterable[tuple[U1, U2, U3, U4]], /
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4]]: ...
    @overload
    def __add__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        other: Iterable[tuple[U1, U2, U3, U4, U5]],
        /,
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4, S5 | U5]]: ...
    @overload
    def __add__(
        self: IndexSetND[_Elem6DT],
        other: Iterable[_Elem6DU],
        /,
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __add__(
        self: IndexSetND[tuple[Hashable, ...]],
        other: Iterable[HashableTupleT],
        /,
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __add__(
        self,
        other: IndexSetND[tuple[Hashable, ...]],
        /,
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    def intersection(self, *others: Iterable[object]) -> IndexSetND[ElemNDT]: ...
    @overload
    def union(  # pyright: ignore[reportOverlappingOverload]
        self, *others: Iterable[ElemNDT]
    ) -> IndexSetND[ElemNDT]: ...
    @overload
    def union(
        self: IndexSetND[tuple[S1, S2]], *others: Iterable[tuple[U1, U2]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2]]: ...
    @overload
    def union(
        self: IndexSetND[tuple[S1, S2, S3]], *others: Iterable[tuple[U1, U2, U3]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3]]: ...
    @overload
    def union(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        *others: Iterable[tuple[U1, U2, U3, U4]],
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4]]: ...
    @overload
    def union(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        *others: Iterable[tuple[U1, U2, U3, U4, U5]],
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4, S5 | U5]]: ...
    @overload
    def union(
        self: IndexSetND[_Elem6DT],
        *others: Iterable[_Elem6DU],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def union(
        self: IndexSetND[tuple[Hashable, ...]],
        *others: Iterable[HashableTupleT],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def union(
        self,
        *others: IndexSetND[tuple[Hashable, ...]],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    def difference(self, *others: Iterable[object]) -> IndexSetND[ElemNDT]: ...
    @overload
    def symmetric_difference(  # pyright: ignore[reportOverlappingOverload]
        self, other: Iterable[ElemNDT]
    ) -> IndexSetND[ElemNDT]: ...
    @overload
    def symmetric_difference(
        self: IndexSetND[tuple[S1, S2]], other: Iterable[tuple[U1, U2]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2]]: ...
    @overload
    def symmetric_difference(
        self: IndexSetND[tuple[S1, S2, S3]], other: Iterable[tuple[U1, U2, U3]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3]]: ...
    @overload
    def symmetric_difference(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: Iterable[tuple[U1, U2, U3, U4]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4]]: ...
    @overload
    def symmetric_difference(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        other: Iterable[tuple[U1, U2, U3, U4, U5]],
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4, S5 | U5]]: ...
    @overload
    def symmetric_difference(
        self: IndexSetND[_Elem6DT],
        other: Iterable[_Elem6DU],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def symmetric_difference(
        self: IndexSetND[tuple[Hashable, ...]],
        other: Iterable[HashableTupleT],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def symmetric_difference(
        self,
        other: IndexSetND[tuple[Hashable, ...]],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __and__(self, other: IndexSetND[ElemNDT]) -> IndexSetND[ElemNDT]: ...
    @overload
    def __and__(
        self: IndexSetND[tuple[S1, S2]], other: IndexSetND[tuple[U1, U2]]
    ) -> IndexSetND[tuple[S1, S2]]: ...
    @overload
    def __and__(
        self: IndexSetND[tuple[S1, S2, S3]], other: IndexSetND[tuple[U1, U2, U3]]
    ) -> IndexSetND[tuple[S1, S2, S3]]: ...
    @overload
    def __and__(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: IndexSetND[tuple[U1, U2, U3, U4]]
    ) -> IndexSetND[tuple[S1, S2, S3, S4]]: ...
    @overload
    def __and__(self: IndexSetND[Elem5DT], other: IndexSetND[Elem5DU]) -> IndexSetND[Elem5DT]: ...
    @overload
    def __and__(
        self: IndexSetND[tuple[Hashable, ...]], other: IndexSetND[HashableTupleT]
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __and__(self, other: IndexSetND[tuple[Hashable, ...]]) -> IndexSetND[ElemNDT]: ...
    @overload  # type: ignore[misc]
    def __iand__(self, other: IndexSetND[ElemNDT]) -> IndexSetND[ElemNDT]: ...
    @overload
    def __iand__(
        self: IndexSetND[tuple[S1, S2]], other: IndexSetND[tuple[U1, U2]]
    ) -> IndexSetND[tuple[S1, S2]]: ...
    @overload
    def __iand__(
        self: IndexSetND[tuple[S1, S2, S3]], other: IndexSetND[tuple[U1, U2, U3]]
    ) -> IndexSetND[tuple[S1, S2, S3]]: ...
    @overload
    def __iand__(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: IndexSetND[tuple[U1, U2, U3, U4]]
    ) -> IndexSetND[tuple[S1, S2, S3, S4]]: ...
    @overload
    def __iand__(self: IndexSetND[Elem5DT], other: IndexSetND[Elem5DU]) -> IndexSetND[Elem5DT]: ...
    @overload
    def __iand__(
        self: IndexSetND[tuple[Hashable, ...]], other: IndexSetND[HashableTupleT]
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __iand__(self, other: IndexSetND[tuple[Hashable, ...]]) -> IndexSetND[ElemNDT]: ...
    @overload
    def __or__(  # pyright: ignore[reportOverlappingOverload]
        self, other: IndexSetND[ElemNDT]
    ) -> IndexSetND[ElemNDT]: ...
    @overload
    def __or__(
        self: IndexSetND[tuple[S1, S2]], other: IndexSetND[tuple[U1, U2]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2]]: ...
    @overload
    def __or__(
        self: IndexSetND[tuple[S1, S2, S3]], other: IndexSetND[tuple[U1, U2, U3]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3]]: ...
    @overload
    def __or__(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        other: IndexSetND[tuple[U1, U2, U3, U4]],
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4]]: ...
    @overload
    def __or__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        other: IndexSetND[tuple[U1, U2, U3, U4, U5]],
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4, S5 | U5]]: ...
    @overload
    def __or__(
        self: IndexSetND[_Elem6DT],
        other: IndexSetND[_Elem6DU],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __or__(
        self: IndexSetND[tuple[Hashable, ...]],
        other: IndexSetND[HashableTupleT],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __or__(
        self,
        other: IndexSetND[tuple[Hashable, ...]],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    def __ior__(self, other: IndexSetND[ElemNDT]) -> IndexSetND[ElemNDT]: ...  # type: ignore[misc]
    @overload
    def __sub__(self, other: IndexSetND[ElemNDT]) -> IndexSetND[ElemNDT]: ...
    @overload
    def __sub__(
        self: IndexSetND[tuple[S1, S2]], other: IndexSetND[tuple[U1, U2]]
    ) -> IndexSetND[tuple[S1, S2]]: ...
    @overload
    def __sub__(
        self: IndexSetND[tuple[S1, S2, S3]], other: IndexSetND[tuple[U1, U2, U3]]
    ) -> IndexSetND[tuple[S1, S2, S3]]: ...
    @overload
    def __sub__(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: IndexSetND[tuple[U1, U2, U3, U4]]
    ) -> IndexSetND[tuple[S1, S2, S3, S4]]: ...
    @overload
    def __sub__(self: IndexSetND[Elem5DT], other: IndexSetND[Elem5DU]) -> IndexSetND[Elem5DT]: ...
    @overload
    def __sub__(
        self: IndexSetND[tuple[Hashable, ...]], other: IndexSetND[HashableTupleT]
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __sub__(self, other: IndexSetND[tuple[Hashable, ...]]) -> IndexSetND[ElemNDT]: ...
    @overload  # type: ignore[misc]
    def __isub__(self, other: IndexSetND[ElemNDT]) -> IndexSetND[ElemNDT]: ...
    @overload
    def __isub__(
        self: IndexSetND[tuple[S1, S2]], other: IndexSetND[tuple[U1, U2]]
    ) -> IndexSetND[tuple[S1, S2]]: ...
    @overload
    def __isub__(
        self: IndexSetND[tuple[S1, S2, S3]], other: IndexSetND[tuple[U1, U2, U3]]
    ) -> IndexSetND[tuple[S1, S2, S3]]: ...
    @overload
    def __isub__(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: IndexSetND[tuple[U1, U2, U3, U4]]
    ) -> IndexSetND[tuple[S1, S2, S3, S4]]: ...
    @overload
    def __isub__(self: IndexSetND[Elem5DT], other: IndexSetND[Elem5DU]) -> IndexSetND[Elem5DT]: ...
    @overload
    def __isub__(
        self: IndexSetND[tuple[Hashable, ...]], other: IndexSetND[HashableTupleT]
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __isub__(self, other: IndexSetND[tuple[Hashable, ...]]) -> IndexSetND[ElemNDT]: ...
    @overload
    def __xor__(  # pyright: ignore[reportOverlappingOverload]
        self, other: IndexSetND[ElemNDT]
    ) -> IndexSetND[ElemNDT]: ...
    @overload
    def __xor__(
        self: IndexSetND[tuple[S1, S2]], other: IndexSetND[tuple[U1, U2]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2]]: ...
    @overload
    def __xor__(
        self: IndexSetND[tuple[S1, S2, S3]], other: IndexSetND[tuple[U1, U2, U3]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3]]: ...
    @overload
    def __xor__(
        self: IndexSetND[tuple[S1, S2, S3, S4]], other: IndexSetND[tuple[U1, U2, U3, U4]]
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4]]: ...
    @overload
    def __xor__(
        self: IndexSetND[tuple[S1, S2, S3, S4, S5]],
        other: IndexSetND[tuple[U1, U2, U3, U4, U5]],
    ) -> IndexSetND[tuple[S1 | U1, S2 | U2, S3 | U3, S4 | U4, S5 | U5]]: ...
    @overload
    def __xor__(
        self: IndexSetND[_Elem6DT],
        other: IndexSetND[_Elem6DU],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __xor__(
        self: IndexSetND[tuple[Hashable, ...]],
        other: IndexSetND[HashableTupleT],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    @overload
    def __xor__(
        self,
        other: IndexSetND[tuple[Hashable, ...]],
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    def __ixor__(self, other: IndexSetND[ElemNDT]) -> IndexSetND[ElemNDT]: ...  # type: ignore[misc]
    def _groupby(self, *indices: int) -> IndexGroup[ElemNDT]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def subset(
        self: IndexSetND[tuple[S1, S2]],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D subset overloads
    @overload
    def subset(
        self: IndexSetND[tuple[S1, S2]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> list[tuple[S1, S2]]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def subset(
        self: IndexSetND[tuple[S1, S2, S3]],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D subset overloads
    @overload
    def subset(
        self: IndexSetND[tuple[S1, S2, S3]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> list[tuple[S1, S2, S3]]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def subset(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D subset overloads
    @overload
    def subset(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> list[tuple[S1, S2, S3, S4]]: ...
    # 5D+ fallback
    @overload
    def subset(
        self: IndexSetND[Elem5DT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> list[Elem5DT]: ...
    # Unknown-arity fallback
    @overload
    def subset(
        self: IndexSetND[tuple[Hashable, ...]],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> list[tuple[Hashable, ...]]: ...
    def _subset(self, *pattern: Any) -> list[ElemNDT]: ...
    # 2D squeeze overloads
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2]],
        index: Literal[0],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[S1]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2]],
        index: Literal[1],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[S2]: ...
    # 3D squeeze overloads
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3]],
        index: Literal[0],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[S1]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3]],
        index: Literal[1],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[S2]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3]],
        index: Literal[2],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[S3]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3]],
        idx1: Literal[0],
        idx2: Literal[1],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[S1, S2]]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3]],
        idx1: Literal[0],
        idx2: Literal[2],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[S1, S3]]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3]],
        idx1: Literal[1],
        idx2: Literal[0],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[S2, S1]]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3]],
        idx1: Literal[1],
        idx2: Literal[2],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[S2, S3]]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3]],
        idx1: Literal[2],
        idx2: Literal[0],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[S3, S1]]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3]],
        idx1: Literal[2],
        idx2: Literal[1],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[S3, S2]]: ...
    # 4D squeeze overloads
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        index: Literal[0],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[S1]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        index: Literal[1],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[S2]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        index: Literal[2],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[S3]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        index: Literal[3],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[S4]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        idx1: Literal[0, 1, 2, 3],
        idx2: Literal[0, 1, 2, 3],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[S1 | S2 | S3 | S4, S1 | S2 | S3 | S4]]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[S1, S2, S3, S4]],
        idx1: Literal[0, 1, 2, 3],
        idx2: Literal[0, 1, 2, 3],
        idx3: Literal[0, 1, 2, 3],
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[S1 | S2 | S3 | S4, S1 | S2 | S3 | S4, S1 | S2 | S3 | S4]]: ...
    # Dynamic int fallbacks for Elem5DT
    @overload
    def squeeze(
        self: IndexSetND[Elem5DT],
        index: int,
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[Hashable]: ...
    @overload
    def squeeze(
        self: IndexSetND[Elem5DT],
        idx1: int,
        idx2: int,
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, Hashable]]: ...
    @overload
    def squeeze(
        self: IndexSetND[Elem5DT],
        idx1: int,
        idx2: int,
        idx3: int,
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, Hashable, Hashable]]: ...
    @overload
    def squeeze(
        self: IndexSetND[Elem5DT],
        idx1: int,
        idx2: int,
        idx3: int,
        idx4: int,
        /,
        *indices: int,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Hashable, ...]]: ...
    # Dynamic int fallbacks for tuple[Hashable, ...]
    @overload
    def squeeze(
        self: IndexSetND[tuple[Hashable, ...]],
        index: int,
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSet1D[Any]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[Hashable, ...]],
        idx1: int,
        idx2: int,
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Any, Any]]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[Hashable, ...]],
        idx1: int,
        idx2: int,
        idx3: int,
        /,
        *,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Any, Any, Any]]: ...
    @overload
    def squeeze(
        self: IndexSetND[tuple[Hashable, ...]],
        idx1: int,
        idx2: int,
        idx3: int,
        idx4: int,
        /,
        *indices: int,
        names: SequenceNotStr[str] | None = None,
    ) -> IndexSetND[tuple[Any, ...]]: ...
    def _squeeze_1d(self, index: int, *, name: str | None = None) -> IndexSet1D[Hashable]: ...
    def _squeeze(
        self, *indices: int, names: SequenceNotStr[str] | None = None
    ) -> IndexSet1D[Hashable] | IndexSetND[tuple[Hashable, ...]]: ...
