# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections import defaultdict
from collections.abc import Hashable, Mapping
from typing import Literal, NoReturn, final, overload

import highspy.highs as _highs
from highspy import Highs as HighsModel  # pyright: ignore[reportAttributeAccessIssue]
from highspy import HighsVarType
from highspy.highs import highs_linear_expression, highs_var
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

class VarDictCore(VarDictBase[ElemT, _highs.highs_var]):
    _Highs: HighsModel
    _type: HighsVarType
    def __init__(
        self,
        highs_var_dict: Mapping[ElemT, highs_var],
        /,
        *,
        indexset: IndexSetBase[ElemT],
        model: HighsModel,
        type: HighsVarType,
    ) -> None: ...
    @property
    def Highs(self) -> HighsModel: ...
    @property
    def type(self) -> HighsVarType: ...
    @staticmethod
    def _validate_highs_var_dict(highs_var_dict: Mapping[ElemT, highs_var]) -> None: ...

@final
class VarDict1D(VarDictCore[Elem1DT], Dict1DMixin[Elem1DT, _highs.highs_var]):
    @deprecated(
        'This class is not meant to be instantiated; VarDict1D is built through the '
        'opti_extensions.highspy.addVariables function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDict1D[Elem1DT]: ...
    @classmethod
    def _create(
        cls,
        highs_var_dict: Mapping[Elem1DT, highs_var],
        indexset: IndexSet1D[Elem1DT],
        /,
        *,
        model: HighsModel,
        type: HighsVarType,
        value_name: str | None = None,
    ) -> VarDict1D[Elem1DT]: ...
    def lookup(self, key: Elem1DT) -> highs_var | Literal[0]: ...
    def sum(self) -> highs_linear_expression: ...
    @overload
    @deprecated('`sum_squares` is not implemented for highspy.', category=None)
    def sum_squares(self, _disallow: Never, /) -> NoReturn: ...
    @overload
    @deprecated('`sum_squares` is not implemented for highspy.', category=None)
    def sum_squares(self, *, _disallow: Never) -> NoReturn: ...
    @overload
    def dot(self, paramdict: ParamDict1D[Elem1DT, ParamT]) -> highs_linear_expression: ...
    @overload
    def dot(self, paramdict: ParamDict1D[Elem1DU, ParamT]) -> highs_linear_expression: ...
    @overload
    def __matmul__(self, paramdict: ParamDict1D[Elem1DT, ParamT]) -> highs_linear_expression: ...
    @overload
    def __matmul__(self, paramdict: ParamDict1D[Elem1DU, ParamT]) -> highs_linear_expression: ...
    @overload
    def __rmatmul__(self, paramdict: ParamDict1D[Elem1DT, ParamT]) -> highs_linear_expression: ...
    @overload
    def __rmatmul__(self, paramdict: ParamDict1D[Elem1DU, ParamT]) -> highs_linear_expression: ...

@final
class VarDictND(VarDictCore[ElemNDT], VarDictNDMixin[ElemNDT, _highs.highs_var]):
    _value_groups: dict[tuple[int, ...], defaultdict[tuple[Hashable, ...], list[_highs.highs_var]]]
    @deprecated(
        'This class is not meant to be instantiated; VarDictND is built through the '
        'opti_extensions.highspy.addVariables function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDictND[ElemNDT]: ...
    @classmethod
    def _create(
        cls,
        highs_var_dict: Mapping[ElemNDT, highs_var],
        indexset: IndexSetND[ElemNDT],
        /,
        *,
        model: HighsModel,
        type: HighsVarType,
        value_name: str | None = None,
    ) -> VarDictND[ElemNDT]: ...
    def lookup(self: VarDictND[tuple[Unpack[Ts]]], *key: Unpack[Ts]) -> highs_var | Literal[0]: ...
    @overload
    def sum(self) -> highs_linear_expression: ...
    @overload
    @deprecated('Wildcard pattern cannot contain all wildcards.', category=None)
    def sum(self: VarDictND[tuple[S1, S2]], __d1: Literal['*'], __d2: Literal['*']) -> Never: ...
    # 2D sum overloads
    @overload
    def sum(
        self: VarDictND[tuple[S1, S2]],
        __d1: S1 | Literal['*'],
        __d2: S2 | Literal['*'],
    ) -> highs_linear_expression: ...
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
    ) -> highs_linear_expression: ...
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
    ) -> highs_linear_expression: ...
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
    ) -> highs_linear_expression: ...
    # Unknown-arity fallback
    @overload
    def sum(
        self: VarDictND[tuple[Hashable, ...]],
        __d1: Hashable,
        __d2: Hashable,
        *pattern: Hashable,
    ) -> highs_linear_expression: ...
    @overload
    @deprecated('`sum_squares` is not implemented for highspy.', category=None)
    def sum_squares(self, _disallow: Never, /) -> NoReturn: ...
    @overload
    @deprecated('`sum_squares` is not implemented for highspy.', category=None)
    def sum_squares(self, *, _disallow: Never) -> NoReturn: ...
    @overload
    def dot(self, paramdict: ParamDictND[ElemNDT, ParamT]) -> highs_linear_expression: ...
    @overload
    def dot(
        self: VarDictND[tuple[S1, S2]],
        paramdict: ParamDictND[tuple[U1, U2], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def dot(
        self: VarDictND[tuple[S1, S2, S3]],
        paramdict: ParamDictND[tuple[U1, U2, U3], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def dot(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        paramdict: ParamDictND[tuple[U1, U2, U3, U4], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def dot(
        self: VarDictND[Elem5DT],
        paramdict: ParamDictND[Elem5DU, ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def dot(
        self: VarDictND[tuple[Hashable, ...]],
        paramdict: ParamDictND[HashableTupleT, ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def dot(
        self,
        paramdict: ParamDictND[tuple[Hashable, ...], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __matmul__(self, paramdict: ParamDictND[ElemNDT, ParamT]) -> highs_linear_expression: ...
    @overload
    def __matmul__(
        self: VarDictND[tuple[S1, S2]],
        paramdict: ParamDictND[tuple[U1, U2], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __matmul__(
        self: VarDictND[tuple[S1, S2, S3]],
        paramdict: ParamDictND[tuple[U1, U2, U3], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __matmul__(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        paramdict: ParamDictND[tuple[U1, U2, U3, U4], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __matmul__(
        self: VarDictND[Elem5DT],
        paramdict: ParamDictND[Elem5DU, ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __matmul__(
        self: VarDictND[tuple[Hashable, ...]],
        paramdict: ParamDictND[HashableTupleT, ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __matmul__(
        self,
        paramdict: ParamDictND[tuple[Hashable, ...], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __rmatmul__(self, paramdict: ParamDictND[ElemNDT, ParamT]) -> highs_linear_expression: ...
    @overload
    def __rmatmul__(
        self: VarDictND[tuple[S1, S2]],
        paramdict: ParamDictND[tuple[U1, U2], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __rmatmul__(
        self: VarDictND[tuple[S1, S2, S3]],
        paramdict: ParamDictND[tuple[U1, U2, U3], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __rmatmul__(
        self: VarDictND[tuple[S1, S2, S3, S4]],
        paramdict: ParamDictND[tuple[U1, U2, U3, U4], ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __rmatmul__(
        self: VarDictND[Elem5DT],
        paramdict: ParamDictND[Elem5DU, ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __rmatmul__(
        self: VarDictND[tuple[Hashable, ...]],
        paramdict: ParamDictND[HashableTupleT, ParamT],
    ) -> highs_linear_expression: ...
    @overload
    def __rmatmul__(
        self,
        paramdict: ParamDictND[tuple[Hashable, ...], ParamT],
    ) -> highs_linear_expression: ...
