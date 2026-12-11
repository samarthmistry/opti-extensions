# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Hashable, Mapping
from typing import overload

import xpress as xp

from .._index_sets import IndexSet1D, IndexSetND
from .._param_dicts import ParamDict1D, ParamDictND
from .._typing import (
    Elem1DT,
    Elem2DLbT,
    Elem2DT,
    Elem2DThrT,
    Elem2DUbT,
    Elem3DLbT,
    Elem3DT,
    Elem3DThrT,
    Elem3DUbT,
    Elem4DLbT,
    Elem4DT,
    Elem4DThrT,
    Elem4DUbT,
    Elem5DLbT,
    Elem5DT,
    Elem5DThrT,
    Elem5DUbT,
    ElemNDLbT,
    ElemNDT,
    ElemNDThrT,
    ElemNDUbT,
    LbKeyT,
    LbParamT,
    ThresholdParamT,
    ThrKeyT,
    UbKeyT,
    UbParamT,
)
from ._var_dicts import VarDict1D, VarDictND

@overload
def addVariables(
    problem: xp.problem,
    indexset: IndexSet1D[Elem1DT],
    name: str | None = ...,
    lb: int | float | ParamDict1D[LbKeyT, LbParamT] | Mapping[Elem1DT, int | float] = ...,
    ub: int | float | ParamDict1D[UbKeyT, UbParamT] | Mapping[Elem1DT, int | float] = ...,
    threshold: int
    | float
    | ParamDict1D[ThrKeyT, ThresholdParamT]
    | Mapping[Elem1DT, int | float] = ...,
    vartype: int = ...,
) -> VarDict1D[Elem1DT]: ...
@overload
def addVariables(
    problem: xp.problem,
    indexset: IndexSetND[ElemNDT],
    name: str | None = ...,
    lb: int | float | ParamDictND[ElemNDT, LbParamT] | Mapping[ElemNDT, int | float] = ...,
    ub: int | float | ParamDictND[ElemNDT, UbParamT] | Mapping[ElemNDT, int | float] = ...,
    threshold: int
    | float
    | ParamDictND[ElemNDT, ThresholdParamT]
    | Mapping[ElemNDT, int | float] = ...,
    vartype: int = ...,
) -> VarDictND[ElemNDT]: ...
@overload
def addVariables(
    problem: xp.problem,
    indexset: IndexSetND[Elem2DT],
    name: str | None = ...,
    lb: int
    | float
    | ParamDictND[Elem2DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | Mapping[Elem2DLbT, int | float] = ...,
    ub: int
    | float
    | ParamDictND[Elem2DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | Mapping[Elem2DUbT, int | float] = ...,
    threshold: int
    | float
    | ParamDictND[Elem2DThrT, ThresholdParamT]
    | ParamDictND[tuple[Hashable, ...], ThresholdParamT]
    | Mapping[Elem2DThrT, int | float] = ...,
    vartype: int = ...,
) -> VarDictND[Elem2DT]: ...
@overload
def addVariables(
    problem: xp.problem,
    indexset: IndexSetND[Elem3DT],
    name: str | None = ...,
    lb: int
    | float
    | ParamDictND[Elem3DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | Mapping[Elem3DLbT, int | float] = ...,
    ub: int
    | float
    | ParamDictND[Elem3DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | Mapping[Elem3DUbT, int | float] = ...,
    threshold: int
    | float
    | ParamDictND[Elem3DThrT, ThresholdParamT]
    | ParamDictND[tuple[Hashable, ...], ThresholdParamT]
    | Mapping[Elem3DThrT, int | float] = ...,
    vartype: int = ...,
) -> VarDictND[Elem3DT]: ...
@overload
def addVariables(
    problem: xp.problem,
    indexset: IndexSetND[Elem4DT],
    name: str | None = ...,
    lb: int
    | float
    | ParamDictND[Elem4DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | Mapping[Elem4DLbT, int | float] = ...,
    ub: int
    | float
    | ParamDictND[Elem4DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | Mapping[Elem4DUbT, int | float] = ...,
    threshold: int
    | float
    | ParamDictND[Elem4DThrT, ThresholdParamT]
    | ParamDictND[tuple[Hashable, ...], ThresholdParamT]
    | Mapping[Elem4DThrT, int | float] = ...,
    vartype: int = ...,
) -> VarDictND[Elem4DT]: ...
@overload
def addVariables(
    problem: xp.problem,
    indexset: IndexSetND[Elem5DT],
    name: str | None = ...,
    lb: int
    | float
    | ParamDictND[Elem5DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | Mapping[Elem5DLbT, int | float] = ...,
    ub: int
    | float
    | ParamDictND[Elem5DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | Mapping[Elem5DUbT, int | float] = ...,
    threshold: int
    | float
    | ParamDictND[Elem5DThrT, ThresholdParamT]
    | ParamDictND[tuple[Hashable, ...], ThresholdParamT]
    | Mapping[Elem5DThrT, int | float] = ...,
    vartype: int = ...,
) -> VarDictND[Elem5DT]: ...
@overload
def addVariables(
    problem: xp.problem,
    indexset: IndexSetND[tuple[Hashable, ...]],
    name: str | None = ...,
    lb: int | float | ParamDictND[ElemNDLbT, LbParamT] | Mapping[ElemNDLbT, int | float] = ...,
    ub: int | float | ParamDictND[ElemNDUbT, UbParamT] | Mapping[ElemNDUbT, int | float] = ...,
    threshold: int
    | float
    | ParamDictND[ElemNDThrT, ThresholdParamT]
    | Mapping[ElemNDThrT, int | float] = ...,
    vartype: int = ...,
) -> VarDictND[tuple[Hashable, ...]]: ...
