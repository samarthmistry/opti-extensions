# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import (
    Hashable,
    ItemsView,
    Iterator,
    KeysView,
    Mapping,
    Sequence,
    ValuesView,
)
from typing import Any, Generic, Literal, NoReturn, TypeVar, overload

from typing_extensions import Never, Unpack, deprecated

from ._index_sets import IndexSet1D, IndexSetBase, IndexSetND
from ._typing import (
    S1,
    S2,
    S3,
    S4,
    DefaultT,
    Elem1DT,
    Elem5DT,
    ElemNDT,
    ElemT,
    MinimalRepresentationPrinter,
    SequenceNotStr,
    Ts,
    ValT,
)

IndexSetT = TypeVar('IndexSetT', bound=IndexSetBase[Any])

class DictBaseMixin(Mapping[ElemT, ValT], Generic[ElemT, ValT, IndexSetT]):
    _data: dict[ElemT, ValT]
    _indexset: IndexSetT
    def __getitem__(self, key: ElemT, /) -> ValT: ...
    def __iter__(self) -> Iterator[ElemT]: ...
    def __len__(self) -> int: ...
    def __contains__(self, key: object, /) -> bool: ...
    def __repr__(self) -> str: ...
    def keys(self) -> KeysView[ElemT]: ...
    def values(self) -> ValuesView[ValT]: ...
    def items(self) -> ItemsView[ElemT, ValT]: ...
    @overload
    def get(self, key: ElemT, default: None = None, /) -> ValT | None: ...
    @overload
    def get(self, key: ElemT, default: ValT, /) -> ValT: ...
    @overload
    def get(self, key: ElemT, default: DefaultT, /) -> ValT | DefaultT: ...
    def _reraise_exc_from_indexset(
        self, exception: Exception, /, *, caller: Literal['IndexSet1D', 'IndexSetND'] | None = None
    ) -> NoReturn: ...

class Dict1DMixin(DictBaseMixin[Elem1DT, ValT, IndexSet1D[Elem1DT]]):
    _key_name: str | None
    _value_name: str | None
    @property
    def key_name(self) -> str | None: ...
    @key_name.setter
    def key_name(self, new: str | None) -> None: ...
    @property
    def value_name(self) -> str | None: ...
    @value_name.setter
    def value_name(self, new: str | None) -> None: ...
    def _get_repr_header(self) -> str: ...
    def __repr__(self) -> str: ...
    def _repr_pretty_(self, p: MinimalRepresentationPrinter, cycle: bool) -> None: ...
    def lookup(self, key: Elem1DT) -> ValT | Literal[0]: ...

class DictNDMixin(DictBaseMixin[ElemNDT, ValT, IndexSetND[ElemNDT]]):
    _key_names: Sequence[str] | None
    _value_name: str | None
    @property
    def key_names(self) -> Sequence[str] | None: ...
    @key_names.setter
    def key_names(self, new: SequenceNotStr[str] | None) -> None: ...
    @property
    def value_name(self) -> str | None: ...
    @value_name.setter
    def value_name(self, new: str | None) -> None: ...
    def _get_repr_header(self) -> str: ...
    def __repr__(self) -> str: ...
    def _repr_pretty_(self, p: MinimalRepresentationPrinter, cycle: bool) -> None: ...
    def lookup(
        self: DictNDMixin[tuple[Unpack[Ts]], ValT], *key: Unpack[Ts]
    ) -> ValT | Literal[0]: ...
    def _subset_keys(self, *pattern: Any) -> list[ElemNDT]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def subset_keys(
        self: DictNDMixin[tuple[S1, S2], ValT],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D subset_keys overloads
    @overload
    def subset_keys(
        self: DictNDMixin[tuple[S1, S2], ValT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> list[tuple[S1, S2]]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def subset_keys(
        self: DictNDMixin[tuple[S1, S2, S3], ValT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D subset_keys overloads
    @overload
    def subset_keys(
        self: DictNDMixin[tuple[S1, S2, S3], ValT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> list[tuple[S1, S2, S3]]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def subset_keys(
        self: DictNDMixin[tuple[S1, S2, S3, S4], ValT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D subset_keys overloads
    @overload
    def subset_keys(
        self: DictNDMixin[tuple[S1, S2, S3, S4], ValT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> list[tuple[S1, S2, S3, S4]]: ...
    # 5D+ fallback
    @overload
    def subset_keys(
        self: DictNDMixin[Elem5DT, ValT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> list[Elem5DT]: ...
    # Unknown-arity fallback
    @overload
    def subset_keys(
        self: DictNDMixin[tuple[Hashable, ...], ValT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> list[tuple[Hashable, ...]]: ...
    def _subset_values(self, *pattern: Any) -> list[ValT]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def subset_values(
        self: DictNDMixin[tuple[S1, S2], ValT],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D subset_values overloads
    @overload
    def subset_values(
        self: DictNDMixin[tuple[S1, S2], ValT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> list[ValT]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def subset_values(
        self: DictNDMixin[tuple[S1, S2, S3], ValT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D subset_values overloads
    @overload
    def subset_values(
        self: DictNDMixin[tuple[S1, S2, S3], ValT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> list[ValT]: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def subset_values(
        self: DictNDMixin[tuple[S1, S2, S3, S4], ValT],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D subset_values overloads
    @overload
    def subset_values(
        self: DictNDMixin[tuple[S1, S2, S3, S4], ValT],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> list[ValT]: ...
    # 5D+ fallback
    @overload
    def subset_values(
        self: DictNDMixin[Elem5DT, ValT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> list[ValT]: ...
    # Unknown-arity fallback
    @overload
    def subset_values(
        self: DictNDMixin[tuple[Hashable, ...], ValT],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> list[ValT]: ...
