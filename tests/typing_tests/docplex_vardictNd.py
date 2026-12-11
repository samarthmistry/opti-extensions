# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Hashable, Mapping
from datetime import date, datetime
from enum import Enum
from typing import Literal
from uuid import UUID, uuid4

import pandas as pd
from docplex.mp.dvar import Var
from docplex.mp.linear import LinearExpr, ZeroExpr
from docplex.mp.model import Model
from docplex.mp.quad import QuadExpr
from typing_extensions import assert_type

from opti_extensions import IndexSetND, ParamDict1D, ParamDictND
from opti_extensions.docplex import VarDictND, add_variables


class Color(Enum):
    RED = 1
    BLUE = 2


mdl = Model()

rng = range(3)
str_ = ['A', 'B', 'C']
dt = [date(2024, 1, 1), date(2024, 2, 1), date(2024, 3, 1)]
dttm = [datetime(2024, 1, 1, 0), datetime(2024, 2, 1, 1), datetime(2024, 3, 1, 2)]
ts = pd.date_range('2024-01-01', '2024-03-01', freq='MS')
_2d = IndexSetND(rng, rng)
_3d = IndexSetND(rng, rng, rng)

# 2D
assert_type(add_variables(mdl, IndexSetND((i, i) for i in rng), 'C'), VarDictND[tuple[int, int]])
assert_type(add_variables(mdl, IndexSetND(str_, ts), 'c'), VarDictND[tuple[str, pd.Timestamp]])

# 3D
assert_type(
    add_variables(mdl, IndexSetND((i, i, i) for i in rng), 'b'),
    VarDictND[tuple[int, int, int]],
)
assert_type(add_variables(mdl, IndexSetND(_2d, ts), 'B'), VarDictND[tuple[int, int, pd.Timestamp]])
assert_type(add_variables(mdl, IndexSetND(dt, _2d), 'B'), VarDictND[tuple[date, int, int]])
assert_type(
    add_variables(mdl, IndexSetND(rng, str_, ts), 'B'),
    VarDictND[tuple[int, str, pd.Timestamp]],
)

# 4D
assert_type(
    add_variables(mdl, IndexSetND((i, i, i, i) for i in rng), 'i'),
    VarDictND[tuple[int, int, int, int]],
)
assert_type(add_variables(mdl, IndexSetND(_3d, dt), 'I'), VarDictND[tuple[int, int, int, date]])
assert_type(add_variables(mdl, IndexSetND(_2d, _2d), 'I'), VarDictND[tuple[int, int, int, int]])
assert_type(
    add_variables(mdl, IndexSetND(_2d, dttm, ts), 'I'),
    VarDictND[tuple[int, int, datetime, pd.Timestamp]],
)
assert_type(add_variables(mdl, IndexSetND(dt, _3d), 'I'), VarDictND[tuple[date, int, int, int]])
assert_type(
    add_variables(mdl, IndexSetND(dttm, _2d, ts), 'I'),
    VarDictND[tuple[datetime, int, int, pd.Timestamp]],
)
assert_type(
    add_variables(mdl, IndexSetND(rng, str_, dttm, ts), 'I'),
    VarDictND[tuple[int, str, datetime, pd.Timestamp]],
)

# 5D
assert_type(
    add_variables(mdl, IndexSetND((i, i, i, i, i) for i in rng), 'sc', lb=1),
    VarDictND[tuple[int, int, int, int, int]],
)
assert_type(
    add_variables(mdl, IndexSetND(rng, str_, dt, dttm, ts), 'si', lb=1),
    VarDictND[tuple[int, str, date, datetime, pd.Timestamp]],
)

# Positive checks: Mixed ParamDict bounds & typed key callbacks
assert_type(
    add_variables(
        mdl,
        IndexSetND(['A', 'B'], [1, 2]),
        'c',
        lb=ParamDictND({('A', 1): 0, ('B', 2): 1}),
        ub=ParamDictND({('A', 1): 1.5, ('B', 2): 2.5}),
        name=lambda elem: f'{elem[0]}_{elem[1]}',
    ),
    VarDictND[tuple[str, int]],
)

# Positive checks: Non-whitelisted scalars (Enum, float, UUID)
assert_type(
    add_variables(mdl, IndexSetND([1.5], [Color.RED]), 'C'),
    VarDictND[tuple[float, Color]],
)
u1, u2 = uuid4(), uuid4()
assert_type(
    add_variables(mdl, IndexSetND([u1], ['A']), 'B'),
    VarDictND[tuple[UUID, str]],
)

# Positive checks: Mapping assignability
v_2d = add_variables(mdl, IndexSetND(['A', 'B'], [1, 2]), 'C')
assert_type(v_2d.to_indexset(), IndexSetND[tuple[str, int]])
m_vnd: Mapping[tuple[str, int], Var] = v_2d

# Positive checks: Exact arity lookup
assert_type(v_2d.lookup('A', 1), Var | Literal[0])

# Positive checks: Subset keys and values
assert_type(v_2d.subset_keys('*', 1), list[tuple[str, int]])
assert_type(v_2d.subset_keys('A', '*'), list[tuple[str, int]])
assert_type(v_2d.subset_values('*', 1), list[Var])
assert_type(v_2d.subset_values('A', '*'), list[Var])

# Positive checks: Sum and sum_squares (full, wildcard, and 5D+)
assert_type(v_2d.sum(), LinearExpr)
assert_type(v_2d.sum('*', 1), LinearExpr | ZeroExpr)
assert_type(v_2d.sum_squares(), QuadExpr)
assert_type(v_2d.sum_squares('*', 1), QuadExpr | ZeroExpr)
v_5d = add_variables(mdl, IndexSetND(['A'], [1], [2], [3], [4]), 'C')
assert_type(v_5d.sum('A', '*', '*', '*', '*'), LinearExpr | ZeroExpr)
assert_type(v_5d.sum_squares('A', '*', '*', '*', '*'), QuadExpr | ZeroExpr)

# Positive checks: Subset-compatible bounds & dot product / @
idx_2d_wide: IndexSetND[tuple[str | int, int]] = IndexSetND(['A', 1], [2])
d_2d_wide: dict[tuple[str | int, int], float] = {('A', 2): 1.5, (1, 2): 2.5}
p_2d_wide = ParamDictND(d_2d_wide)
p_2d = ParamDictND({('A', 1): 1, ('B', 2): 2})
v_2d_wide = add_variables(
    mdl,
    idx_2d_wide,
    'C',
    lb=p_2d,
    ub=ParamDictND({(1, 2): 5.5}),
)
assert_type(v_2d_wide, VarDictND[tuple[str | int, int]])
assert_type(v_2d.dot(p_2d), LinearExpr | ZeroExpr)
assert_type(v_2d @ p_2d, LinearExpr | ZeroExpr)
assert_type(p_2d @ v_2d, LinearExpr | ZeroExpr)
assert_type(v_2d_wide.dot(p_2d), LinearExpr | ZeroExpr)
assert_type(v_2d_wide @ p_2d, LinearExpr | ZeroExpr)
assert_type(p_2d @ v_2d_wide, LinearExpr | ZeroExpr)
assert_type(v_2d.dot(p_2d_wide), LinearExpr | ZeroExpr)
assert_type(v_2d @ p_2d_wide, LinearExpr | ZeroExpr)
assert_type(p_2d_wide @ v_2d, LinearExpr | ZeroExpr)

# Positive checks: Unknown-arity IndexSetND with fixed-arity ParamDictND bounds & dot
df_nd = pd.DataFrame({'a': ['A', 'B'], 'b': [1, 2], 'v': [10, 20]})
idx_unk = IndexSetND.from_dataframe(df_nd)
p_unk = ParamDictND.from_dataframe(df_nd, key_cols=['a', 'b'], value_col='v')
v_unk = add_variables(mdl, idx_unk, 'C', lb=p_2d, ub=p_2d_wide)
assert_type(v_unk, VarDictND[tuple[Hashable, ...]])
v_2d_from_unk = add_variables(mdl, IndexSetND(['A', 'B'], [1, 2]), 'C', lb=p_unk, ub=p_2d)
assert_type(v_2d_from_unk, VarDictND[tuple[str, int]])
assert_type(
    add_variables(mdl, IndexSetND(['A', 'B'], [1, 2]), 'SC', lb=p_unk, ub=p_unk),
    VarDictND[tuple[str, int]],
)
assert_type(v_unk.dot(p_2d), LinearExpr | ZeroExpr)
assert_type(v_unk @ p_2d, LinearExpr | ZeroExpr)
assert_type(p_2d @ v_unk, LinearExpr | ZeroExpr)
assert_type(v_2d.dot(p_unk), LinearExpr | ZeroExpr)
assert_type(v_2d @ p_unk, LinearExpr | ZeroExpr)
assert_type(p_unk @ v_2d, LinearExpr | ZeroExpr)

# Negative checks: 1D-vs-ND & cross-arity bounds / dot, and @final subclassing blocked
p_1d = ParamDict1D({'A': 1.0})
p_3d = ParamDictND({('A', 1, 2): 1.0})
add_variables(mdl, idx_2d_wide, 'C', lb=p_1d)  # type: ignore[call-overload]
add_variables(mdl, idx_2d_wide, 'C', lb=p_3d)  # type: ignore[call-overload]
v_2d.dot(p_1d)  # type: ignore[call-overload]
v_2d.dot(p_3d)  # type: ignore[arg-type]
_ = v_2d @ p_1d  # type: ignore[operator]
_ = v_2d @ p_3d  # type: ignore[operator]
_ = p_3d @ v_2d  # type: ignore[operator]


class BadVarDictND(VarDictND[tuple[str, int]]):  # type: ignore[misc]
    pass


# Negative checks: Direct instantiation & composition LSP / mutating operations blocked
VarDictND()  # type: ignore[call-arg]
d_nd_bad: dict[tuple[str, int], Var] = v_2d  # type: ignore[assignment]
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
v_2d_int = add_variables(mdl, IndexSetND([1, 2], [3, 4]), 'C')


# Deprecated overloads return `Never`; guard them so that subsequent code stays reachable
def _check() -> bool:
    return True


if _check():
    v_2d_int.subset_keys('*', '*')  # type: ignore[deprecated]
v_2d.subset_keys('A', 'wrong')  # type: ignore[call-overload]
v_2d.subset_keys('A')  # type: ignore[call-overload]
v_2d.subset_values(123, '*')  # type: ignore[call-overload]
v_2d.sum('A', 'wrong')  # type: ignore[call-overload]
v_2d.sum_squares('A', 'wrong')  # type: ignore[call-overload]
v_2d.sum('A', 1, 2, 3, 4)  # type: ignore[call-overload]
v_2d.sum_squares('A', 1, 2, 3, 4)  # type: ignore[call-overload]

# Negative checks: In-place union blocked (checked last so v_2d is not widened earlier)
v_2d |= {}  # type: ignore[operator]
