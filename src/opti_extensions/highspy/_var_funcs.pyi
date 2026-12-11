# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Hashable, Mapping, Sequence
from typing import overload

from highspy import Highs, HighsVarType  # pyright: ignore[reportAttributeAccessIssue]

from .._index_sets import IndexSet1D, IndexSetND
from .._param_dicts import ParamDict1D, ParamDictND
from .._typing import (
    Elem1DT,
    Elem2DLbT,
    Elem2DObjT,
    Elem2DT,
    Elem2DUbT,
    Elem3DLbT,
    Elem3DObjT,
    Elem3DT,
    Elem3DUbT,
    Elem4DLbT,
    Elem4DObjT,
    Elem4DT,
    Elem4DUbT,
    Elem5DLbT,
    Elem5DObjT,
    Elem5DT,
    Elem5DUbT,
    ElemNDLbT,
    ElemNDObjT,
    ElemNDT,
    ElemNDUbT,
    LbKeyT,
    LbParamT,
    ObjKeyT,
    ObjParamT,
    SequenceNotStr,
    UbKeyT,
    UbParamT,
)
from ._var_dicts import VarDict1D, VarDictND

@overload
def addVariables(
    model: Highs,
    indexset: IndexSet1D[Elem1DT],
    lb: int
    | float
    | Sequence[int | float]
    | ParamDict1D[LbKeyT, LbParamT]
    | Mapping[Elem1DT, int | float] = ...,
    ub: int
    | float
    | Sequence[int | float]
    | ParamDict1D[UbKeyT, UbParamT]
    | Mapping[Elem1DT, int | float] = ...,
    obj: int
    | float
    | Sequence[int | float]
    | ParamDict1D[ObjKeyT, ObjParamT]
    | Mapping[Elem1DT, int | float] = ...,
    type: HighsVarType = ...,
    name: SequenceNotStr[str] | None = ...,
    name_prefix: str | None = ...,
) -> VarDict1D[Elem1DT]: ...
@overload
def addVariables(
    model: Highs,
    indexset: IndexSetND[ElemNDT],
    lb: int
    | float
    | Sequence[int | float]
    | ParamDictND[ElemNDT, LbParamT]
    | Mapping[ElemNDT, int | float] = ...,
    ub: int
    | float
    | Sequence[int | float]
    | ParamDictND[ElemNDT, UbParamT]
    | Mapping[ElemNDT, int | float] = ...,
    obj: int
    | float
    | Sequence[int | float]
    | ParamDictND[ElemNDT, ObjParamT]
    | Mapping[ElemNDT, int | float] = ...,
    type: HighsVarType = ...,
    name: SequenceNotStr[str] | None = ...,
    name_prefix: str | None = ...,
) -> VarDictND[ElemNDT]: ...
@overload
def addVariables(
    model: Highs,
    indexset: IndexSetND[Elem2DT],
    lb: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem2DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | Mapping[Elem2DLbT, int | float] = ...,
    ub: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem2DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | Mapping[Elem2DUbT, int | float] = ...,
    obj: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem2DObjT, ObjParamT]
    | ParamDictND[tuple[Hashable, ...], ObjParamT]
    | Mapping[Elem2DObjT, int | float] = ...,
    type: HighsVarType = ...,
    name: SequenceNotStr[str] | None = ...,
    name_prefix: str | None = ...,
) -> VarDictND[Elem2DT]: ...
@overload
def addVariables(
    model: Highs,
    indexset: IndexSetND[Elem3DT],
    lb: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem3DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | Mapping[Elem3DLbT, int | float] = ...,
    ub: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem3DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | Mapping[Elem3DUbT, int | float] = ...,
    obj: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem3DObjT, ObjParamT]
    | ParamDictND[tuple[Hashable, ...], ObjParamT]
    | Mapping[Elem3DObjT, int | float] = ...,
    type: HighsVarType = ...,
    name: SequenceNotStr[str] | None = ...,
    name_prefix: str | None = ...,
) -> VarDictND[Elem3DT]: ...
@overload
def addVariables(
    model: Highs,
    indexset: IndexSetND[Elem4DT],
    lb: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem4DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | Mapping[Elem4DLbT, int | float] = ...,
    ub: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem4DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | Mapping[Elem4DUbT, int | float] = ...,
    obj: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem4DObjT, ObjParamT]
    | ParamDictND[tuple[Hashable, ...], ObjParamT]
    | Mapping[Elem4DObjT, int | float] = ...,
    type: HighsVarType = ...,
    name: SequenceNotStr[str] | None = ...,
    name_prefix: str | None = ...,
) -> VarDictND[Elem4DT]: ...
@overload
def addVariables(
    model: Highs,
    indexset: IndexSetND[Elem5DT],
    lb: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem5DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | Mapping[Elem5DLbT, int | float] = ...,
    ub: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem5DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | Mapping[Elem5DUbT, int | float] = ...,
    obj: int
    | float
    | Sequence[int | float]
    | ParamDictND[Elem5DObjT, ObjParamT]
    | ParamDictND[tuple[Hashable, ...], ObjParamT]
    | Mapping[Elem5DObjT, int | float] = ...,
    type: HighsVarType = ...,
    name: SequenceNotStr[str] | None = ...,
    name_prefix: str | None = ...,
) -> VarDictND[Elem5DT]: ...
@overload
def addVariables(
    model: Highs,
    indexset: IndexSetND[tuple[Hashable, ...]],
    lb: int
    | float
    | Sequence[int | float]
    | ParamDictND[ElemNDLbT, LbParamT]
    | Mapping[ElemNDLbT, int | float] = ...,
    ub: int
    | float
    | Sequence[int | float]
    | ParamDictND[ElemNDUbT, UbParamT]
    | Mapping[ElemNDUbT, int | float] = ...,
    obj: int
    | float
    | Sequence[int | float]
    | ParamDictND[ElemNDObjT, ObjParamT]
    | Mapping[ElemNDObjT, int | float] = ...,
    type: HighsVarType = ...,
    name: SequenceNotStr[str] | None = ...,
    name_prefix: str | None = ...,
) -> VarDictND[tuple[Hashable, ...]]: ...
