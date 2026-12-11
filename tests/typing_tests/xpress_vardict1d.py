# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Mapping
from datetime import date, datetime
from enum import Enum
from uuid import UUID, uuid4

import pandas as pd
import xpress as xp
from typing_extensions import assert_type

from opti_extensions import IndexSet1D, ParamDict1D, ParamDictND
from opti_extensions.xpress import VarDict1D, addVariables


class Color(Enum):
    RED = 1
    BLUE = 2


prob = xp.problem()

# Builtin types
assert_type(
    addVariables(prob, IndexSet1D(range(3)), vartype=xp.continuous),
    VarDict1D[int],
)
assert_type(
    addVariables(prob, IndexSet1D([0, 1, 2]), vartype=xp.continuous),
    VarDict1D[int],
)
assert_type(
    addVariables(prob, IndexSet1D(['A', 'B', 'C']), vartype=xp.binary),
    VarDict1D[str],
)
assert_type(
    addVariables(
        prob, IndexSet1D([date(2024, 1, 1), date(2024, 2, 1), date(2024, 3, 1)]), vartype=xp.integer
    ),
    VarDict1D[date],
)
assert_type(
    addVariables(
        prob,
        IndexSet1D([datetime(2024, 1, 1, 0), datetime(2024, 2, 1, 1), datetime(2024, 3, 1, 2)]),
        lb=1,
        vartype=xp.semicontinuous,
    ),
    VarDict1D[datetime],
)
assert_type(
    addVariables(
        prob,
        IndexSet1D(pd.date_range('2024-01-01', '2024-03-01', freq='MS')),
        lb=1,
        vartype=xp.semiinteger,
    ),
    VarDict1D[pd.Timestamp],
)

# Positive checks: Non-whitelisted scalars (Enum, float, UUID)
assert_type(
    addVariables(prob, IndexSet1D([1.5, 2.5]), vartype=xp.continuous),
    VarDict1D[float],
)
assert_type(
    addVariables(prob, IndexSet1D([Color.RED, Color.BLUE]), vartype=xp.binary),
    VarDict1D[Color],
)
u1, u2 = uuid4(), uuid4()
assert_type(
    addVariables(prob, IndexSet1D([u1, u2]), vartype=xp.integer),
    VarDict1D[UUID],
)

# Positive checks: Mapping assignability
v_str = addVariables(prob, IndexSet1D(['A', 'B']), vartype=xp.continuous)
assert_type(v_str.to_indexset(), IndexSet1D[str])
m_v: Mapping[str, xp.var] = v_str

# Positive checks: Subset-compatible bounds & dot product / @
idx_wide_1d: IndexSet1D[str | int] = IndexSet1D(['A', 1])
p_wide_1d: ParamDict1D[str | int, float] = ParamDict1D({'A': 1.5, 1: 2.5})
v_wide_1d = addVariables(
    prob,
    idx_wide_1d,
    lb=ParamDict1D({'A': 0}),
    ub=ParamDict1D({1: 5.5}),
    threshold=ParamDict1D({'A': 2}),
    vartype=xp.continuous,
)
assert_type(v_wide_1d, VarDict1D[str | int])
assert_type(v_str.sum(), xp.Expression)
assert_type(v_str.sum_squares(), xp.Expression)
p_str = ParamDict1D({'A': 1, 'B': 2})
assert_type(v_str.dot(p_str), xp.Expression)
assert_type(v_str @ p_str, xp.Expression)
assert_type(p_str @ v_str, xp.Expression)
assert_type(v_wide_1d.dot(p_str), xp.Expression)
assert_type(v_wide_1d @ p_str, xp.Expression)
assert_type(p_str @ v_wide_1d, xp.Expression)
assert_type(v_str.dot(p_wide_1d), xp.Expression)
assert_type(v_str @ p_wide_1d, xp.Expression)
assert_type(p_wide_1d @ v_str, xp.Expression)

# Negative checks: 1D-vs-ND mismatch on bounds & dot, and @final subclassing blocked
p_2d = ParamDictND({('A', 1): 1.0})
addVariables(prob, idx_wide_1d, lb=p_2d)  # type: ignore[misc]
addVariables(prob, idx_wide_1d, ub=p_2d)  # type: ignore[misc]
addVariables(prob, idx_wide_1d, threshold=p_2d)  # type: ignore[misc]
v_str.dot(p_2d)  # type: ignore[call-overload]
_ = v_str @ p_2d  # type: ignore[operator]
_ = p_2d @ v_str  # type: ignore[operator]


class BadVarDict1D(VarDict1D[str]):  # type: ignore[misc]
    pass


# Negative checks: Direct instantiation & composition LSP / mutating operations blocked
VarDict1D()  # type: ignore[call-arg]
d_bad: dict[str, xp.var] = v_str  # type: ignore[assignment]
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
v_str |= {}  # type: ignore[operator]
