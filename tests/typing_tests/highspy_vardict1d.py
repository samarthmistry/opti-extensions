# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Mapping
from datetime import date, datetime
from enum import Enum
from uuid import UUID, uuid4

import pandas as pd
from highspy import (
    Highs,  # pyright: ignore[reportAttributeAccessIssue]
    HighsVarType,
)
from highspy.highs import highs_linear_expression, highs_var
from typing_extensions import assert_type

from opti_extensions import IndexSet1D, ParamDict1D, ParamDictND
from opti_extensions.highspy import VarDict1D, addVariables


class Color(Enum):
    RED = 1
    BLUE = 2


mdl = Highs()

# Builtin types
assert_type(
    addVariables(mdl, IndexSet1D(range(3)), type=HighsVarType.kContinuous),
    VarDict1D[int],
)
assert_type(
    addVariables(mdl, IndexSet1D([0, 1, 2]), type=HighsVarType.kContinuous),
    VarDict1D[int],
)
assert_type(
    addVariables(mdl, IndexSet1D(['A', 'B', 'C']), type=HighsVarType.kInteger),
    VarDict1D[str],
)
assert_type(
    addVariables(
        mdl,
        IndexSet1D([date(2024, 1, 1), date(2024, 2, 1), date(2024, 3, 1)]),
        type=HighsVarType.kInteger,
    ),
    VarDict1D[date],
)
assert_type(
    addVariables(
        mdl,
        IndexSet1D([datetime(2024, 1, 1, 0), datetime(2024, 2, 1, 1), datetime(2024, 3, 1, 2)]),
        lb=1,
        type=HighsVarType.kContinuous,
    ),
    VarDict1D[datetime],
)
assert_type(
    addVariables(
        mdl,
        IndexSet1D(pd.date_range('2024-01-01', '2024-03-01', freq='MS')),
        lb=1,
        type=HighsVarType.kInteger,
    ),
    VarDict1D[pd.Timestamp],
)

# Positive checks: Non-whitelisted scalars (Enum, float, UUID)
assert_type(
    addVariables(mdl, IndexSet1D([1.5, 2.5]), type=HighsVarType.kContinuous),
    VarDict1D[float],
)
assert_type(
    addVariables(mdl, IndexSet1D([Color.RED, Color.BLUE]), type=HighsVarType.kInteger),
    VarDict1D[Color],
)
u1, u2 = uuid4(), uuid4()
assert_type(
    addVariables(mdl, IndexSet1D([u1, u2]), type=HighsVarType.kInteger),
    VarDict1D[UUID],
)

# Positive checks: Mapping assignability
v_str = addVariables(mdl, IndexSet1D(['A', 'B']), type=HighsVarType.kContinuous)
assert_type(v_str.to_indexset(), IndexSet1D[str])
m_v: Mapping[str, highs_var] = v_str

# Positive checks: Subset-compatible bounds & dot product / @
idx_wide_1d: IndexSet1D[str | int] = IndexSet1D(['A', 1])
p_wide_1d: ParamDict1D[str | int, float] = ParamDict1D({'A': 1.5, 1: 2.5})
v_wide_1d = addVariables(
    mdl,
    idx_wide_1d,
    lb=ParamDict1D({'A': 0}),
    ub=ParamDict1D({1: 5.5}),
    obj=ParamDict1D({'A': 2}),
    type=HighsVarType.kContinuous,
)
assert_type(v_wide_1d, VarDict1D[str | int])
p_str = ParamDict1D({'A': 1, 'B': 2})
assert_type(v_str.dot(p_str), highs_linear_expression)
assert_type(v_str @ p_str, highs_linear_expression)
assert_type(p_str @ v_str, highs_linear_expression)
assert_type(v_wide_1d.dot(p_str), highs_linear_expression)
assert_type(v_wide_1d @ p_str, highs_linear_expression)
assert_type(p_str @ v_wide_1d, highs_linear_expression)
assert_type(v_str.dot(p_wide_1d), highs_linear_expression)
assert_type(v_str @ p_wide_1d, highs_linear_expression)
assert_type(p_wide_1d @ v_str, highs_linear_expression)

# Negative checks: 1D-vs-ND mismatch on bounds & dot, and @final subclassing blocked
p_2d = ParamDictND({('A', 1): 1.0})
addVariables(mdl, idx_wide_1d, lb=p_2d)  # type: ignore[misc]
addVariables(mdl, idx_wide_1d, ub=p_2d)  # type: ignore[misc]
addVariables(mdl, idx_wide_1d, obj=p_2d)  # type: ignore[misc]
v_str.dot(p_2d)  # type: ignore[call-overload]
_ = v_str @ p_2d  # type: ignore[operator]
_ = p_2d @ v_str  # type: ignore[operator]


class BadVarDict1D(VarDict1D[str]):  # type: ignore[misc]
    pass


# Negative checks: Direct instantiation & bare-str name guard blocked
VarDict1D()  # type: ignore[call-arg]
addVariables(mdl, IndexSet1D(['A', 'B']), name='xy')  # type: ignore[call-overload]

# Negative checks: Composition LSP & unsupported mutating methods blocked
d_bad: dict[str, highs_var] = v_str  # type: ignore[assignment]
v_str.clear()  # type: ignore[attr-defined]
v_str.update({})  # type: ignore[attr-defined]
v_str.copy()  # type: ignore[attr-defined]
v_str.pop('A')  # type: ignore[attr-defined]
v_str.popitem()  # type: ignore[attr-defined]
v_str.setdefault('A', v_str['A'])  # type: ignore[attr-defined]
VarDict1D.fromkeys(['A'])  # type: ignore[attr-defined]
v_str['A'] = v_str['A']  # type: ignore[index]
del v_str['A']  # type: ignore[attr-defined]
_ = v_str | {}  # type: ignore[operator]
_ = {} | v_str  # type: ignore[operator]


# Negative checks: sum_squares not supported in highspy
def _check() -> bool:
    return True


if _check():
    v_str.sum_squares()  # type: ignore[call-overload]
if _check():
    v_str.sum_squares('A')  # type: ignore[call-overload]
if _check():
    v_str.sum_squares(foo=1)  # type: ignore[call-overload]

# Negative checks: In-place union blocked (checked last so v_str is not widened earlier)
v_str |= {}  # type: ignore[operator]
