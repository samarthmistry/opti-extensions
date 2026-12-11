# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Hashable, Mapping
from datetime import date, datetime
from enum import Enum
from typing import Literal
from uuid import UUID, uuid4

import pandas as pd
from highspy import (
    Highs,  # pyright: ignore[reportAttributeAccessIssue]
    HighsVarType,
)
from highspy.highs import highs_linear_expression, highs_var
from typing_extensions import assert_type

from opti_extensions import IndexSetND, ParamDict1D, ParamDictND
from opti_extensions.highspy import VarDictND, addVariables


class Color(Enum):
    RED = 1
    BLUE = 2


mdl = Highs()

rng = range(3)
str_ = ['A', 'B', 'C']
dt = [date(2024, 1, 1), date(2024, 2, 1), date(2024, 3, 1)]
dttm = [datetime(2024, 1, 1, 0), datetime(2024, 2, 1, 1), datetime(2024, 3, 1, 2)]
ts = pd.date_range('2024-01-01', '2024-03-01', freq='MS')
_2d = IndexSetND(rng, rng)
_3d = IndexSetND(rng, rng, rng)

# 2
assert_type(
    addVariables(mdl, IndexSetND((i, i) for i in rng), type=HighsVarType.kContinuous),
    VarDictND[tuple[int, int]],
)
assert_type(
    addVariables(mdl, IndexSetND(str_, ts), type=HighsVarType.kContinuous),
    VarDictND[tuple[str, pd.Timestamp]],
)

# 3
assert_type(
    addVariables(mdl, IndexSetND((i, i, i) for i in rng), type=HighsVarType.kInteger),
    VarDictND[tuple[int, int, int]],
)
assert_type(
    addVariables(mdl, IndexSetND(_2d, ts), type=HighsVarType.kInteger),
    VarDictND[tuple[int, int, pd.Timestamp]],
)
assert_type(
    addVariables(mdl, IndexSetND(dt, _2d), type=HighsVarType.kInteger),
    VarDictND[tuple[date, int, int]],
)
assert_type(
    addVariables(mdl, IndexSetND(rng, str_, ts), type=HighsVarType.kInteger),
    VarDictND[tuple[int, str, pd.Timestamp]],
)

# 4
assert_type(
    addVariables(mdl, IndexSetND((i, i, i, i) for i in rng), type=HighsVarType.kContinuous),
    VarDictND[tuple[int, int, int, int]],
)
assert_type(
    addVariables(mdl, IndexSetND(_3d, dt), type=HighsVarType.kContinuous),
    VarDictND[tuple[int, int, int, date]],
)
assert_type(
    addVariables(mdl, IndexSetND(_2d, _2d), type=HighsVarType.kContinuous),
    VarDictND[tuple[int, int, int, int]],
)
assert_type(
    addVariables(mdl, IndexSetND(_2d, dttm, ts), type=HighsVarType.kContinuous),
    VarDictND[tuple[int, int, datetime, pd.Timestamp]],
)
assert_type(
    addVariables(mdl, IndexSetND(dt, _3d), type=HighsVarType.kContinuous),
    VarDictND[tuple[date, int, int, int]],
)
assert_type(
    addVariables(mdl, IndexSetND(dttm, _2d, ts), type=HighsVarType.kContinuous),
    VarDictND[tuple[datetime, int, int, pd.Timestamp]],
)
assert_type(
    addVariables(mdl, IndexSetND(rng, str_, dttm, ts), type=HighsVarType.kContinuous),
    VarDictND[tuple[int, str, datetime, pd.Timestamp]],
)

# 5
assert_type(
    addVariables(mdl, IndexSetND((i, i, i, i, i) for i in rng), lb=1, type=HighsVarType.kInteger),
    VarDictND[tuple[int, int, int, int, int]],
)
assert_type(
    addVariables(mdl, IndexSetND(rng, str_, dt, dttm, ts), lb=1, type=HighsVarType.kInteger),
    VarDictND[tuple[int, str, date, datetime, pd.Timestamp]],
)

# Positive checks: Non-whitelisted scalars (Enum, float, UUID)
assert_type(
    addVariables(mdl, IndexSetND([1.5], [Color.RED]), type=HighsVarType.kContinuous),
    VarDictND[tuple[float, Color]],
)
u1, u2 = uuid4(), uuid4()
assert_type(
    addVariables(mdl, IndexSetND([u1], ['A']), type=HighsVarType.kInteger),
    VarDictND[tuple[UUID, str]],
)

# Positive checks: Mapping assignability
v_2d = addVariables(mdl, IndexSetND(['A', 'B'], [1, 2]), type=HighsVarType.kContinuous)
assert_type(v_2d.to_indexset(), IndexSetND[tuple[str, int]])
m_vnd: Mapping[tuple[str, int], highs_var] = v_2d

# Positive checks: Exact arity lookup
assert_type(v_2d.lookup('A', 1), highs_var | Literal[0])

# Positive checks: Subset keys and values
assert_type(v_2d.subset_keys('*', 1), list[tuple[str, int]])
assert_type(v_2d.subset_keys('A', '*'), list[tuple[str, int]])
assert_type(v_2d.subset_values('*', 1), list[highs_var])
assert_type(v_2d.subset_values('A', '*'), list[highs_var])

# Positive checks: Sum (full, wildcard, and 5D+)
assert_type(v_2d.sum(), highs_linear_expression)
assert_type(v_2d.sum('*', 1), highs_linear_expression)
v_5d = addVariables(mdl, IndexSetND(['A'], [1], [2], [3], [4]), type=HighsVarType.kContinuous)
assert_type(v_5d.sum('A', '*', '*', '*', '*'), highs_linear_expression)

# Positive checks: Subset-compatible bounds & dot product / @
idx_2d_wide: IndexSetND[tuple[str | int, int]] = IndexSetND(['A', 1], [2])
d_2d_wide: dict[tuple[str | int, int], float] = {('A', 2): 1.5, (1, 2): 2.5}
p_2d_wide = ParamDictND(d_2d_wide)
p_2d = ParamDictND({('A', 1): 1, ('B', 2): 2})
v_2d_wide = addVariables(
    mdl,
    idx_2d_wide,
    lb=p_2d,
    ub=ParamDictND({(1, 2): 5.5}),
    obj={('A', 2): 2.0},
    type=HighsVarType.kContinuous,
)
assert_type(v_2d_wide, VarDictND[tuple[str | int, int]])
assert_type(v_2d.dot(p_2d), highs_linear_expression)
assert_type(v_2d @ p_2d, highs_linear_expression)
assert_type(p_2d @ v_2d, highs_linear_expression)
assert_type(v_2d_wide.dot(p_2d), highs_linear_expression)
assert_type(v_2d_wide @ p_2d, highs_linear_expression)
assert_type(p_2d @ v_2d_wide, highs_linear_expression)
assert_type(v_2d.dot(p_2d_wide), highs_linear_expression)
assert_type(v_2d @ p_2d_wide, highs_linear_expression)
assert_type(p_2d_wide @ v_2d, highs_linear_expression)

# Positive checks: Unknown-arity IndexSetND with fixed-arity ParamDictND bounds & dot
df_nd = pd.DataFrame({'a': ['A', 'B'], 'b': [1, 2], 'v': [10, 20]})
idx_unk = IndexSetND.from_dataframe(df_nd)
p_unk = ParamDictND.from_dataframe(df_nd, key_cols=['a', 'b'], value_col='v')
v_unk = addVariables(mdl, idx_unk, lb=p_2d, ub=p_2d_wide, type=HighsVarType.kContinuous)
assert_type(v_unk, VarDictND[tuple[Hashable, ...]])
v_2d_from_unk = addVariables(
    mdl,
    IndexSetND(['A', 'B'], [1, 2]),
    lb=p_unk,
    ub=p_2d,
    obj=p_unk,
    type=HighsVarType.kContinuous,
)
assert_type(v_2d_from_unk, VarDictND[tuple[str, int]])
assert_type(v_unk.dot(p_2d), highs_linear_expression)
assert_type(v_unk @ p_2d, highs_linear_expression)
assert_type(p_2d @ v_unk, highs_linear_expression)
assert_type(v_2d.dot(p_unk), highs_linear_expression)
assert_type(v_2d @ p_unk, highs_linear_expression)
assert_type(p_unk @ v_2d, highs_linear_expression)

# Negative checks: 1D-vs-ND & cross-arity bounds / dot, and @final subclassing blocked
p_1d = ParamDict1D({'A': 1.0})
p_3d = ParamDictND({('A', 1, 2): 1.0})
addVariables(mdl, idx_2d_wide, lb=p_1d)  # type: ignore[misc]
addVariables(mdl, idx_2d_wide, lb=p_3d)  # type: ignore[misc]
d_3d: dict[tuple[str, int, int], float] = {('A', 1, 2): 5.0}
addVariables(mdl, idx_2d_wide, ub=d_3d)  # type: ignore[misc]
v_2d.dot(p_1d)  # type: ignore[call-overload]
v_2d.dot(p_3d)  # type: ignore[arg-type]
_ = v_2d @ p_1d  # type: ignore[operator]
_ = v_2d @ p_3d  # type: ignore[operator]
_ = p_3d @ v_2d  # type: ignore[operator]


class BadVarDictND(VarDictND[tuple[str, int]]):  # type: ignore[misc]
    pass


# Negative checks: Direct instantiation & bare-str name guard blocked
VarDictND()  # type: ignore[call-arg]
addVariables(mdl, IndexSetND(['A', 'B'], [1, 2]), name='xy')  # type: ignore[call-overload]

# Negative checks: Composition LSP & unsupported mutating methods blocked
d_nd_bad: dict[tuple[str, int], highs_var] = v_2d  # type: ignore[assignment]
v_2d.clear()  # type: ignore[attr-defined]
v_2d.update({})  # type: ignore[attr-defined]
v_2d.copy()  # type: ignore[attr-defined]
v_2d.pop(('A', 1))  # type: ignore[attr-defined]
v_2d.popitem()  # type: ignore[attr-defined]
v_2d.setdefault(('A', 1), v_2d['A', 1])  # type: ignore[attr-defined]
VarDictND.fromkeys([('A', 1)])  # type: ignore[attr-defined]
v_2d['A', 1] = v_2d['A', 1]  # type: ignore[index]
del v_2d['A', 1]  # type: ignore[attr-defined]
_ = v_2d | {}  # type: ignore[operator]
_ = {} | v_2d  # type: ignore[operator]

# Negative checks: Wrong arity lookup
v_2d.lookup('A')  # type: ignore[call-arg]
v_2d.lookup('A', 1, 2)  # type: ignore[call-arg]

# Negative checks: Invalid wildcard patterns & 5D+ arity trap on 2D VarDictND
v_2d_int = addVariables(mdl, IndexSetND([1, 2], [3, 4]), type=HighsVarType.kContinuous)


def _check() -> bool:
    return True


if _check():
    v_2d_int.subset_keys('*', '*')  # type: ignore[deprecated]
v_2d.subset_keys('A', 'wrong')  # type: ignore[call-overload]
v_2d.subset_keys('A')  # type: ignore[call-overload]
v_2d.subset_values(123, '*')  # type: ignore[call-overload]
v_2d.sum('A', 'wrong')  # type: ignore[call-overload]
v_2d.sum('A', 1, 2, 3, 4)  # type: ignore[call-overload]

# Negative checks: sum_squares not supported in highspy
if _check():
    v_2d.sum_squares()  # type: ignore[call-overload]
if _check():
    v_2d.sum_squares('*', 1)  # type: ignore[call-overload]
if _check():
    v_2d.sum_squares(foo=1)  # type: ignore[call-overload]

# Negative checks: In-place union blocked (checked last so v_2d is not widened earlier)
v_2d |= {}  # type: ignore[operator]
