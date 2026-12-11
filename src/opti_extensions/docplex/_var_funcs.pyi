# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Callable, Hashable, Sequence
from typing import Literal, TypeAlias, overload

from docplex.mp.dvar import Var
from docplex.mp.model import Model

from .._index_sets import IndexSet1D, IndexSetND
from .._param_dicts import ParamDict1D, ParamDictND
from .._typing import (
    Elem1DT,
    Elem2DLbT,
    Elem2DT,
    Elem2DUbT,
    Elem3DLbT,
    Elem3DT,
    Elem3DUbT,
    Elem4DLbT,
    Elem4DT,
    Elem4DUbT,
    Elem5DLbT,
    Elem5DT,
    Elem5DUbT,
    ElemNDLbT,
    ElemNDT,
    ElemNDUbT,
    LbKeyT,
    LbParamT,
    UbKeyT,
    UbParamT,
)
from ._var_dicts import VarDict1D, VarDictND

_AllVarTypeStr: TypeAlias = Literal[
    'continuous',
    'integer',
    'binary',
    'semicontinuous',
    'semiinteger',
    'C',
    'I',
    'B',
    'SC',
    'SI',
    'c',
    'i',
    'b',
    'sc',
    'si',
]
_StdVarTypeStr: TypeAlias = Literal[
    'continuous',
    'integer',
    'binary',
    'C',
    'I',
    'B',
    'c',
    'i',
    'b',
]

@overload
def add_variable(
    model: Model,
    vartype: _AllVarTypeStr,
    lb: int | float,
    ub: int | float | None = ...,
    name: str | None = ...,
) -> Var: ...
@overload
def add_variable(
    model: Model,
    vartype: _StdVarTypeStr,
    lb: int | float | None = ...,
    ub: int | float | None = ...,
    name: str | None = ...,
) -> Var: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSet1D[Elem1DT],
    vartype: _AllVarTypeStr,
    lb: int
    | float
    | Sequence[int | float]
    | Callable[[Elem1DT], int | float]
    | ParamDict1D[LbKeyT, LbParamT],
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem1DT], int | float | None]
    | ParamDict1D[UbKeyT, UbParamT]
    | None = ...,
    name: str | Callable[[Elem1DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDict1D[Elem1DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSet1D[Elem1DT],
    vartype: _StdVarTypeStr,
    lb: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem1DT], int | float | None]
    | ParamDict1D[LbKeyT, LbParamT]
    | None = ...,
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem1DT], int | float | None]
    | ParamDict1D[UbKeyT, UbParamT]
    | None = ...,
    name: str | Callable[[Elem1DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDict1D[Elem1DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[ElemNDT],
    vartype: _AllVarTypeStr,
    lb: int
    | float
    | Sequence[int | float]
    | Callable[[ElemNDT], int | float]
    | ParamDictND[ElemNDT, LbParamT],
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[ElemNDT], int | float | None]
    | ParamDictND[ElemNDT, UbParamT]
    | None = ...,
    name: str | Callable[[ElemNDT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[ElemNDT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[ElemNDT],
    vartype: _StdVarTypeStr,
    lb: int
    | float
    | Sequence[int | float | None]
    | Callable[[ElemNDT], int | float | None]
    | ParamDictND[ElemNDT, LbParamT]
    | None = ...,
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[ElemNDT], int | float | None]
    | ParamDictND[ElemNDT, UbParamT]
    | None = ...,
    name: str | Callable[[ElemNDT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[ElemNDT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[Elem2DT],
    vartype: _AllVarTypeStr,
    lb: int
    | float
    | Sequence[int | float]
    | Callable[[Elem2DT], int | float]
    | ParamDictND[Elem2DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT],
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem2DT], int | float | None]
    | ParamDictND[Elem2DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | None = ...,
    name: str | Callable[[Elem2DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[Elem2DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[Elem2DT],
    vartype: _StdVarTypeStr,
    lb: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem2DT], int | float | None]
    | ParamDictND[Elem2DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | None = ...,
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem2DT], int | float | None]
    | ParamDictND[Elem2DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | None = ...,
    name: str | Callable[[Elem2DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[Elem2DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[Elem3DT],
    vartype: _AllVarTypeStr,
    lb: int
    | float
    | Sequence[int | float]
    | Callable[[Elem3DT], int | float]
    | ParamDictND[Elem3DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT],
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem3DT], int | float | None]
    | ParamDictND[Elem3DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | None = ...,
    name: str | Callable[[Elem3DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[Elem3DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[Elem3DT],
    vartype: _StdVarTypeStr,
    lb: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem3DT], int | float | None]
    | ParamDictND[Elem3DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | None = ...,
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem3DT], int | float | None]
    | ParamDictND[Elem3DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | None = ...,
    name: str | Callable[[Elem3DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[Elem3DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[Elem4DT],
    vartype: _AllVarTypeStr,
    lb: int
    | float
    | Sequence[int | float]
    | Callable[[Elem4DT], int | float]
    | ParamDictND[Elem4DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT],
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem4DT], int | float | None]
    | ParamDictND[Elem4DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | None = ...,
    name: str | Callable[[Elem4DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[Elem4DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[Elem4DT],
    vartype: _StdVarTypeStr,
    lb: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem4DT], int | float | None]
    | ParamDictND[Elem4DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | None = ...,
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem4DT], int | float | None]
    | ParamDictND[Elem4DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | None = ...,
    name: str | Callable[[Elem4DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[Elem4DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[Elem5DT],
    vartype: _AllVarTypeStr,
    lb: int
    | float
    | Sequence[int | float]
    | Callable[[Elem5DT], int | float]
    | ParamDictND[Elem5DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT],
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem5DT], int | float | None]
    | ParamDictND[Elem5DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | None = ...,
    name: str | Callable[[Elem5DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[Elem5DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[Elem5DT],
    vartype: _StdVarTypeStr,
    lb: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem5DT], int | float | None]
    | ParamDictND[Elem5DLbT, LbParamT]
    | ParamDictND[tuple[Hashable, ...], LbParamT]
    | None = ...,
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[Elem5DT], int | float | None]
    | ParamDictND[Elem5DUbT, UbParamT]
    | ParamDictND[tuple[Hashable, ...], UbParamT]
    | None = ...,
    name: str | Callable[[Elem5DT], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[Elem5DT]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[tuple[Hashable, ...]],
    vartype: _AllVarTypeStr,
    lb: int
    | float
    | Sequence[int | float]
    | Callable[[tuple[Hashable, ...]], int | float]
    | ParamDictND[ElemNDLbT, LbParamT],
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[tuple[Hashable, ...]], int | float | None]
    | ParamDictND[ElemNDUbT, UbParamT]
    | None = ...,
    name: str | Callable[[tuple[Hashable, ...]], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[tuple[Hashable, ...]]: ...
@overload
def add_variables(
    model: Model,
    indexset: IndexSetND[tuple[Hashable, ...]],
    vartype: _StdVarTypeStr,
    lb: int
    | float
    | Sequence[int | float | None]
    | Callable[[tuple[Hashable, ...]], int | float | None]
    | ParamDictND[ElemNDLbT, LbParamT]
    | None = ...,
    ub: int
    | float
    | Sequence[int | float | None]
    | Callable[[tuple[Hashable, ...]], int | float | None]
    | ParamDictND[ElemNDUbT, UbParamT]
    | None = ...,
    name: str | Callable[[tuple[Hashable, ...]], str] | None = ...,
    key_format: str | None = ...,
) -> VarDictND[tuple[Hashable, ...]]: ...
