# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Shared typing primitives, protocols, and type aliases."""

from __future__ import annotations

import datetime
from collections.abc import Hashable, Iterator, Sequence
from typing import Any, Protocol, TypeAlias, TypeVar, overload, runtime_checkable

from typing_extensions import TypeVarTuple, Unpack

AttrT = TypeVar('AttrT')
T_co = TypeVar('T_co', covariant=True)
ValT = TypeVar('ValT')
DefaultT = TypeVar('DefaultT')
VarT = TypeVar('VarT')

ElemT = TypeVar('ElemT')
Elem1DT = TypeVar('Elem1DT', bound=Hashable)
Elem1DU = TypeVar('Elem1DU', bound=Hashable)
# Use tuple[Any, ...] on class-level TypeVars; pyrefly 1.4.1 collapses S1, S2 to Hashable
# when bounded by tuple[Hashable, ...]. Hashability is enforced on HashableTupleT & overloads.
ElemNDT = TypeVar('ElemNDT', bound=tuple[Any, ...])
ElemNDU = TypeVar('ElemNDU', bound=tuple[Any, ...])
HashableTupleT = TypeVar('HashableTupleT', bound=tuple[Hashable, ...])
ElemNDLbT = TypeVar('ElemNDLbT', bound=tuple[Hashable, ...])
ElemNDUbT = TypeVar('ElemNDUbT', bound=tuple[Hashable, ...])
ElemNDObjT = TypeVar('ElemNDObjT', bound=tuple[Hashable, ...])
ElemNDThrT = TypeVar('ElemNDThrT', bound=tuple[Hashable, ...])
Elem2PlusT = TypeVar(
    'Elem2PlusT',
    bound=tuple[Hashable, Hashable, Unpack[tuple[Hashable, ...]]],
)
Elem2DT = TypeVar('Elem2DT', bound=tuple[Hashable, Hashable])
Elem2DLbT = TypeVar('Elem2DLbT', bound=tuple[Hashable, Hashable])
Elem2DUbT = TypeVar('Elem2DUbT', bound=tuple[Hashable, Hashable])
Elem2DObjT = TypeVar('Elem2DObjT', bound=tuple[Hashable, Hashable])
Elem2DThrT = TypeVar('Elem2DThrT', bound=tuple[Hashable, Hashable])
Elem3DT = TypeVar('Elem3DT', bound=tuple[Hashable, Hashable, Hashable])
Elem3DLbT = TypeVar('Elem3DLbT', bound=tuple[Hashable, Hashable, Hashable])
Elem3DUbT = TypeVar('Elem3DUbT', bound=tuple[Hashable, Hashable, Hashable])
Elem3DObjT = TypeVar('Elem3DObjT', bound=tuple[Hashable, Hashable, Hashable])
Elem3DThrT = TypeVar('Elem3DThrT', bound=tuple[Hashable, Hashable, Hashable])
Elem4DT = TypeVar('Elem4DT', bound=tuple[Hashable, Hashable, Hashable, Hashable])
Elem4DLbT = TypeVar('Elem4DLbT', bound=tuple[Hashable, Hashable, Hashable, Hashable])
Elem4DUbT = TypeVar('Elem4DUbT', bound=tuple[Hashable, Hashable, Hashable, Hashable])
Elem4DObjT = TypeVar('Elem4DObjT', bound=tuple[Hashable, Hashable, Hashable, Hashable])
Elem4DThrT = TypeVar('Elem4DThrT', bound=tuple[Hashable, Hashable, Hashable, Hashable])
Elem5DT = TypeVar(
    'Elem5DT',
    bound=tuple[Hashable, Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]],
)
Elem5DU = TypeVar(
    'Elem5DU',
    bound=tuple[Hashable, Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]],
)
Elem5DLbT = TypeVar(
    'Elem5DLbT',
    bound=tuple[Hashable, Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]],
)
Elem5DUbT = TypeVar(
    'Elem5DUbT',
    bound=tuple[Hashable, Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]],
)
Elem5DObjT = TypeVar(
    'Elem5DObjT',
    bound=tuple[Hashable, Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]],
)
Elem5DThrT = TypeVar(
    'Elem5DThrT',
    bound=tuple[Hashable, Hashable, Hashable, Hashable, Hashable, Unpack[tuple[Hashable, ...]]],
)

ParamT = TypeVar('ParamT', bound=int | float)
ParamValT = TypeVar('ParamValT', bound=int | float)
LbParamT = TypeVar('LbParamT', bound=int | float)
UbParamT = TypeVar('UbParamT', bound=int | float)
ObjParamT = TypeVar('ObjParamT', bound=int | float)
ThresholdParamT = TypeVar('ThresholdParamT', bound=int | float)
LbKeyT = TypeVar('LbKeyT', bound=Hashable)
UbKeyT = TypeVar('UbKeyT', bound=Hashable)
ObjKeyT = TypeVar('ObjKeyT', bound=Hashable)
ThrKeyT = TypeVar('ThrKeyT', bound=Hashable)

S1 = TypeVar('S1', bound=Hashable)
S2 = TypeVar('S2', bound=Hashable)
S3 = TypeVar('S3', bound=Hashable)
S4 = TypeVar('S4', bound=Hashable)
S5 = TypeVar('S5', bound=Hashable)

U1 = TypeVar('U1', bound=Hashable)
U2 = TypeVar('U2', bound=Hashable)
U3 = TypeVar('U3', bound=Hashable)
U4 = TypeVar('U4', bound=Hashable)
U5 = TypeVar('U5', bound=Hashable)

Ts = TypeVarTuple('Ts')

PdScalar: TypeAlias = (
    bytes
    | bool
    | int
    | float
    | complex
    | str
    | datetime.date
    | datetime.time
    | datetime.datetime
    | datetime.timedelta
)
PdScalarT = TypeVar('PdScalarT', bound=PdScalar)
SeriesValT = TypeVar('SeriesValT', bound=PdScalar)
IdxElemT = TypeVar('IdxElemT')


class MinimalRepresentationPrinter(Protocol):
    """Minimal protocol for `IPython.lib.pretty.RepresentationPrinter`."""

    def text(self, obj: str) -> None: ...  # numpydoc ignore=GL08
    def pretty(self, obj: Any) -> None: ...  # numpydoc ignore=GL08


@runtime_checkable
class SupportsWrite(Protocol):
    """Protocol for stream objects supporting string write and flush."""

    def write(self, s: str, /) -> object: ...  # numpydoc ignore=GL08
    def flush(self) -> object: ...  # numpydoc ignore=GL08


class SupportsRichComparison(Protocol):
    """Protocol for types supporting rich less-than comparison (`<`)."""

    def __lt__(self, other: Any, /) -> bool: ...  # numpydoc ignore=GL08


class SupportsRichComparisonHashable(SupportsRichComparison, Protocol):
    """Protocol for hashable types supporting rich less-than comparison (`<`)."""

    def __hash__(self) -> int: ...  # numpydoc ignore=GL08


SupportsRichComparisonT = TypeVar('SupportsRichComparisonT', bound=SupportsRichComparison)
SupportsRichComparisonHashableT = TypeVar(
    'SupportsRichComparisonHashableT', bound=SupportsRichComparisonHashable
)
SupportsRichComparisonTupleT = TypeVar(
    'SupportsRichComparisonTupleT', bound=tuple[SupportsRichComparisonHashable, ...]
)


class SequenceNotStr(Protocol[T_co]):
    """Protocol matching sequences of `T_co` except `str` and `bytes`."""

    @overload
    def __getitem__(self, index: int, /) -> T_co: ...  # numpydoc ignore=GL08

    @overload
    def __getitem__(self, index: slice, /) -> Sequence[T_co]: ...  # numpydoc ignore=GL08

    def __contains__(self, value: object, /) -> bool: ...  # numpydoc ignore=GL08
    def __len__(self) -> int: ...  # numpydoc ignore=GL08
    def __iter__(self) -> Iterator[T_co]: ...  # numpydoc ignore=GL08
    def __reversed__(self) -> Iterator[T_co]: ...  # numpydoc ignore=GL08
