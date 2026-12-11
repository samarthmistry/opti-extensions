# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections import defaultdict
from collections.abc import Hashable, Mapping
from typing import Literal, final, overload

from gurobipy import LinExpr, QuadExpr, Var
from gurobipy import Model as GurobiModel
from typing_extensions import Never, Unpack, deprecated

from .._dict_mixins import Dict1DMixin
from .._index_sets import IndexSet1D, IndexSetBase, IndexSetND
from .._param_dicts import ParamDict1D, ParamDictND
from .._typing import (
    S1,
    S2,
    S3,
    S4,
    U1,
    U2,
    U3,
    U4,
    Elem1DT,
    Elem1DU,
    Elem5DT,
    Elem5DU,
    ElemNDT,
    ElemT,
    HashableTupleT,
    ParamT,
    Ts,
)
from .._var_dict_base import VarDictBase, VarDictNDMixin

class VarDictCore(VarDictBase[ElemT, Var]):
    _Model: GurobiModel
    _VType: str
    def __init__(
        self,
        gp_var_dict: Mapping[ElemT, Var],
        /,
        *,
        indexset: IndexSetBase[ElemT],
        model: GurobiModel,
        vtype: str,
    ) -> None: ...
    @property
    def Model(self) -> GurobiModel: ...
    @property
    def VType(self) -> str: ...
    @staticmethod
    def _validate_gp_var_dict(gp_var_dict: Mapping[ElemT, Var]) -> None: ...

@final
class VarDict1D(VarDictCore[Elem1DT], Dict1DMixin[Elem1DT, Var]):
    @deprecated(
        'This class is not meant to be instantiated; VarDict1D is built through the '
        'opti_extensions.gurobipy.addVars function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDict1D[Elem1DT]: ...
    @classmethod
    def _create(
        cls,
        gp_var_dict: Mapping[Elem1DT, Var],
        indexset: IndexSet1D[Elem1DT],
        /,
        *,
        model: GurobiModel,
        vtype: str,
        value_name: str | None = None,
    ) -> VarDict1D[Elem1DT]: ...
    def lookup(self, key: Elem1DT) -> Var | Literal[0]: ...
    def sum(self) -> LinExpr: ...
    def sum_squares(self) -> QuadExpr: ...
    @overload
    def dot(self, paramdict: ParamDict1D[Elem1DT, ParamT]) -> LinExpr: ...
    @overload
    def dot(self, paramdict: ParamDict1D[Elem1DU, ParamT]) -> LinExpr: ...
    @overload
    def __matmul__(self, paramdict: ParamDict1D[Elem1DT, ParamT]) -> LinExpr: ...
    @overload
    def __matmul__(self, paramdict: ParamDict1D[Elem1DU, ParamT]) -> LinExpr: ...
    @overload
    def __rmatmul__(self, paramdict: ParamDict1D[Elem1DT, ParamT]) -> LinExpr: ...
    @overload
    def __rmatmul__(self, paramdict: ParamDict1D[Elem1DU, ParamT]) -> LinExpr: ...

@final
class VarDictND(VarDictCore[ElemNDT], VarDictNDMixin[ElemNDT, Var]):
    _value_groups: dict[tuple[int, ...], defaultdict[tuple[Hashable, ...], list[Var]]]
    @deprecated(
        'This class is not meant to be instantiated; VarDictND is built through the '
        'opti_extensions.gurobipy.addVars function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDictND[ElemNDT]: ...
    @classmethod
    def _create(
        cls,
        gp_var_dict: Mapping[ElemNDT, Var],
        indexset: IndexSetND[ElemNDT],
        /,
        *,
        model: GurobiModel,
        vtype: str,
        value_name: str | None = None,
    ) -> VarDictND[ElemNDT]: ...
    def lookup(self: VarDictND[tuple[Unpack[Ts]]], *key: Unpack[Ts]) -> Var | Literal[0]: ...
    @overload
    def sum(self) -> LinExpr: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum(self: VarDictND[tuple[S1, S2]], __d1: Literal['*'], __d2: Literal['*']) -> Never: ...
    # 2D sum overloads
    @overload
    def sum(
        self: VarDictND[tuple[S1, S2]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> LinExpr: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum(
        self: VarDictND[tuple[S1, S2, S3]],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D sum overloads
    @overload
    def sum(
        self: VarDictND[tuple[S1, S2, S3]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> LinExpr: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D sum overloads
    @overload
    def sum(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> LinExpr: ...
    # 5D+ fallback
    @overload
    def sum(
        self: VarDictND[Elem5DT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> LinExpr: ...
    # Unknown-arity fallback
    @overload
    def sum(
        self: VarDictND[tuple[Hashable, ...]],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> LinExpr: ...
    @overload
    def sum_squares(self) -> QuadExpr: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum_squares(
        self: VarDictND[tuple[S1, S2]],
        __d1: Literal['*'],
        __d2: Literal['*'],
    ) -> Never: ...
    # 2D sum_squares overloads
    @overload
    def sum_squares(
        self: VarDictND[tuple[S1, S2]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> QuadExpr | LinExpr: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum_squares(
        self: VarDictND[tuple[S1, S2, S3]],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
    ) -> Never: ...
    # 3D sum_squares overloads
    @overload
    def sum_squares(
        self: VarDictND[tuple[S1, S2, S3]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
    ) -> QuadExpr | LinExpr: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum_squares(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        __d1: Literal['*'],
        __d2: Literal['*'],
        __d3: Literal['*'],
        __d4: Literal['*'],
    ) -> Never: ...
    # 4D sum_squares overloads
    @overload
    def sum_squares(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
        __d3: S3 | Literal['*'],
        __d4: S4 | Literal['*'],
    ) -> QuadExpr | LinExpr: ...
    # 5D+ fallback
    @overload
    def sum_squares(
        self: VarDictND[Elem5DT],
        __d1: Hashable,
        __d2: Hashable,
        __d3: Hashable,
        __d4: Hashable,
        __d5: Hashable,
        *pattern: Hashable,
    ) -> QuadExpr | LinExpr: ...
    # Unknown-arity fallback
    @overload
    def sum_squares(
        self: VarDictND[tuple[Hashable, ...]],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> QuadExpr | LinExpr: ...
    @overload
    def dot(self, paramdict: ParamDictND[ElemNDT, ParamT]) -> LinExpr: ...
    @overload
    def dot(
        self: VarDictND[tuple[S1, S2]],
        paramdict: ParamDictND[tuple[U1, U2], ParamT],
    ) -> LinExpr: ...
    @overload
    def dot(
        self: VarDictND[tuple[S1, S2, S3]],
        paramdict: ParamDictND[tuple[U1, U2, U3], ParamT],
    ) -> LinExpr: ...
    @overload
    def dot(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        paramdict: ParamDictND[tuple[U1, U2, U3, U4], ParamT],
    ) -> LinExpr: ...
    @overload
    def dot(self: VarDictND[Elem5DT], paramdict: ParamDictND[Elem5DU, ParamT]) -> LinExpr: ...
    @overload
    def dot(
        self: VarDictND[tuple[Hashable, ...]],
        paramdict: ParamDictND[HashableTupleT, ParamT],
    ) -> LinExpr: ...
    @overload
    def dot(self, paramdict: ParamDictND[tuple[Hashable, ...], ParamT]) -> LinExpr: ...
    @overload
    def __matmul__(self, paramdict: ParamDictND[ElemNDT, ParamT]) -> LinExpr: ...
    @overload
    def __matmul__(
        self: VarDictND[tuple[S1, S2]],
        paramdict: ParamDictND[tuple[U1, U2], ParamT],
    ) -> LinExpr: ...
    @overload
    def __matmul__(
        self: VarDictND[tuple[S1, S2, S3]],
        paramdict: ParamDictND[tuple[U1, U2, U3], ParamT],
    ) -> LinExpr: ...
    @overload
    def __matmul__(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        paramdict: ParamDictND[tuple[U1, U2, U3, U4], ParamT],
    ) -> LinExpr: ...
    @overload
    def __matmul__(
        self: VarDictND[Elem5DT], paramdict: ParamDictND[Elem5DU, ParamT]
    ) -> LinExpr: ...
    @overload
    def __matmul__(
        self: VarDictND[tuple[Hashable, ...]],
        paramdict: ParamDictND[HashableTupleT, ParamT],
    ) -> LinExpr: ...
    @overload
    def __matmul__(self, paramdict: ParamDictND[tuple[Hashable, ...], ParamT]) -> LinExpr: ...
    @overload
    def __rmatmul__(self, paramdict: ParamDictND[ElemNDT, ParamT]) -> LinExpr: ...
    @overload
    def __rmatmul__(
        self: VarDictND[tuple[S1, S2]],
        paramdict: ParamDictND[tuple[U1, U2], ParamT],
    ) -> LinExpr: ...
    @overload
    def __rmatmul__(
        self: VarDictND[tuple[S1, S2, S3]],
        paramdict: ParamDictND[tuple[U1, U2, U3], ParamT],
    ) -> LinExpr: ...
    @overload
    def __rmatmul__(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        paramdict: ParamDictND[tuple[U1, U2, U3, U4], ParamT],
    ) -> LinExpr: ...
    @overload
    def __rmatmul__(
        self: VarDictND[Elem5DT], paramdict: ParamDictND[Elem5DU, ParamT]
    ) -> LinExpr: ...
    @overload
    def __rmatmul__(
        self: VarDictND[tuple[Hashable, ...]],
        paramdict: ParamDictND[HashableTupleT, ParamT],
    ) -> LinExpr: ...
    @overload
    def __rmatmul__(self, paramdict: ParamDictND[tuple[Hashable, ...], ParamT]) -> LinExpr: ...
