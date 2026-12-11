# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

from collections.abc import Hashable, MutableSequence, Sequence
from datetime import date, datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

import pandas as pd
from typing_extensions import assert_type

from opti_extensions import IndexSet1D, IndexSetND


class Color(Enum):
    RED = 1
    BLUE = 2


rng = range(3)
str_ = ['A', 'B', 'C']
dt = [date(2024, 1, 1), date(2024, 2, 1), date(2024, 3, 1)]
dttm = [datetime(2024, 1, 1, 0), datetime(2024, 2, 1, 1), datetime(2024, 3, 1, 2)]
ts = pd.date_range('2024-01-01', '2024-03-01', freq='MS')
_2d = IndexSetND(rng, rng)
_3d = IndexSetND(rng, rng, rng)

# 2D Cartesian products
assert_type(IndexSetND((i, i) for i in rng), IndexSetND[tuple[int, int]])
assert_type(IndexSetND(str_, ts), IndexSetND[tuple[str, pd.Timestamp]])

# 3D Cartesian products
assert_type(IndexSetND((i, i, i) for i in rng), IndexSetND[tuple[int, int, int]])
assert_type(IndexSetND(_2d, ts), IndexSetND[tuple[int, int, pd.Timestamp]])
assert_type(IndexSetND(dt, _2d), IndexSetND[tuple[date, int, int]])
assert_type(IndexSetND(rng, str_, ts), IndexSetND[tuple[int, str, pd.Timestamp]])

# 4D Cartesian products
assert_type(IndexSetND((i, i, i, i) for i in rng), IndexSetND[tuple[int, int, int, int]])
assert_type(IndexSetND(_3d, dt), IndexSetND[tuple[int, int, int, date]])
assert_type(IndexSetND(_2d, _2d), IndexSetND[tuple[int, int, int, int]])
assert_type(IndexSetND(_2d, dttm, ts), IndexSetND[tuple[int, int, datetime, pd.Timestamp]])
assert_type(IndexSetND(dt, _3d), IndexSetND[tuple[date, int, int, int]])
assert_type(IndexSetND(dttm, _2d, ts), IndexSetND[tuple[datetime, int, int, pd.Timestamp]])
assert_type(IndexSetND(rng, str_, dttm, ts), IndexSetND[tuple[int, str, datetime, pd.Timestamp]])

# 5D Cartesian products
assert_type(IndexSetND((i, i, i, i, i) for i in rng), IndexSetND[tuple[int, int, int, int, int]])
assert_type(
    IndexSetND(rng, str_, dt, dttm, ts), IndexSetND[tuple[int, str, date, datetime, pd.Timestamp]]
)

# Positive checks: Non-whitelisted scalars (Enum, float, UUID)
assert_type(IndexSetND([1.5], [Color.RED]), IndexSetND[tuple[float, Color]])
u1, u2 = uuid4(), uuid4()
assert_type(IndexSetND([Color.RED], [u1]), IndexSetND[tuple[Color, UUID]])

# Positive checks: 0-arg constructor with target annotation
arcs: IndexSetND[tuple[str, int]] = IndexSetND()
assert_type(arcs, IndexSetND[tuple[str, int]])

# Positive checks: MutableSequence / Sequence assignability
seq_nd: Sequence[tuple[str, int]] = arcs
mut_seq_nd: MutableSequence[tuple[str, int]] = arcs

# Positive checks: count, pop, and __contains__ with object
assert_type(arcs.count(('A', 1)), int)
assert_type(arcs.count(123), int)
assert_type(arcs.pop(), tuple[str, int])
assert_type(arcs.pop(0), tuple[str, int])
val_nd: object = ('A', 1)
if val_nd in arcs:
    pass

# Positive checks: Concatenation and set operations
assert_type(arcs + arcs, IndexSetND[tuple[str, int]])
assert_type(arcs + [('B', 2)], IndexSetND[tuple[str, int]])
assert_type(arcs.intersection([('A', 1)]), IndexSetND[tuple[str, int]])
assert_type(arcs.difference([('A', 1)]), IndexSetND[tuple[str, int]])
assert_type(arcs.isdisjoint([('A', 1)]), bool)

# Positive checks: Arity-typed __le__
s_2d_typed = IndexSetND(['A', 'B'], [1, 2])
assert_type(s_2d_typed <= s_2d_typed, bool)
assert_type(s_2d_typed <= (IndexSet1D(['A']), IndexSet1D([1])), bool)

# Positive checks: Squeeze with Literal dimension indices
assert_type(s_2d_typed.squeeze(0), IndexSet1D[str])
assert_type(s_2d_typed.squeeze(1), IndexSet1D[int])
s_3d_typed = IndexSetND(['A'], [1], [1.5])
assert_type(s_3d_typed.squeeze(0), IndexSet1D[str])
assert_type(s_3d_typed.squeeze(1), IndexSet1D[int])
assert_type(s_3d_typed.squeeze(2), IndexSet1D[float])
assert_type(s_3d_typed.squeeze(0, 1), IndexSetND[tuple[str, int]])
assert_type(s_3d_typed.squeeze(0, 2), IndexSetND[tuple[str, float]])
assert_type(s_3d_typed.squeeze(1, 2), IndexSetND[tuple[int, float]])

# Positive checks: 5D flattening, 6D+ multi-arg flattening & wildcard subset
assert_type(IndexSetND(_2d, _3d), IndexSetND[tuple[int, int, int, int, int]])
assert_type(IndexSetND(_2d, _2d, _2d), IndexSetND[tuple[Hashable, ...]])
assert_type(IndexSetND(_3d, _3d), IndexSetND[tuple[Hashable, ...]])
assert_type(IndexSetND(_2d, rng, rng, rng, rng), IndexSetND[tuple[Hashable, ...]])
s_5d = IndexSetND(['A'], [1], [2], [3], [4])
assert_type(s_5d.subset('*', 1, 2, 3, 4), list[tuple[str, int, int, int, int]])

# Positive checks: Subset with Literal['*'] wildcards
assert_type(s_2d_typed.subset('*', 1), list[tuple[str, int]])
assert_type(s_2d_typed.subset('A', '*'), list[tuple[str, int]])
assert_type(s_3d_typed.subset('*', 1, 1.5), list[tuple[str, int, float]])
assert_type(s_3d_typed.subset('A', '*', 1.5), list[tuple[str, int, float]])
assert_type(s_3d_typed.subset('A', 1, '*'), list[tuple[str, int, float]])

# Negative checks: Invalid 1D / non-tuple constructor inputs & bare-str names guard
IndexSetND([1, 2, 3])  # type: ignore[type-var]
IndexSetND('abc')  # type: ignore[type-var]
IndexSetND(rng, rng, names='ab')  # type: ignore[call-overload]

# Negative checks: Cross-arity union
s_2d_typed.union(s_3d_typed)  # type: ignore[arg-type]
s_2d_typed | s_3d_typed  # type: ignore[operator]

# Positive check: valid squeeze permutation on 4D, plus dynamic int on 5D+ & unknown-arity
s_4d = IndexSetND(['A'], [1], [1.5], [date(2024, 1, 1)])
assert_type(s_4d.squeeze(0), IndexSet1D[str])
assert_type(
    s_4d.squeeze(2, 1, 0),
    IndexSetND[tuple[str | int | float | date, str | int | float | date, str | int | float | date]],
)
dim = int('0')  # plain `int`; `dim: int = 0` would be narrowed to `Literal[0]` by pyright
assert_type(s_5d.squeeze(dim), IndexSet1D[Hashable])
df_ex = pd.DataFrame({'k': ['A', 'B'], 'k2': [1, 2]})
df_idx = IndexSetND.from_dataframe(df_ex)
assert_type(IndexSetND(df_idx, ['t1', 't2']), IndexSetND[tuple[Hashable, ...]])
s_unk_sq: IndexSet1D[Any] = df_idx.squeeze(dim)

# Positive checks: Subset-compatible comparisons and non-widening set ops
s_2d_wide: IndexSetND[tuple[str | int, int]] = IndexSetND(['A', 1], [2])
assert_type(s_2d_typed < s_2d_wide, bool)
assert_type(s_2d_typed <= s_2d_wide, bool)
assert_type(s_2d_typed > s_2d_wide, bool)
assert_type(s_2d_typed >= s_2d_wide, bool)
assert_type(s_2d_wide < s_2d_typed, bool)
assert_type(s_2d_typed & s_2d_wide, IndexSetND[tuple[str, int]])
assert_type(s_2d_typed - s_2d_wide, IndexSetND[tuple[str, int]])
assert_type(s_2d_wide & s_2d_typed, IndexSetND[tuple[str | int, int]])
assert_type(s_2d_wide - s_2d_typed, IndexSetND[tuple[str | int, int]])
s_2d_typed &= s_2d_wide
s_2d_typed -= s_2d_wide
assert_type(s_2d_typed, IndexSetND[tuple[str, int]])

# Positive checks: Unknown-arity vs fixed-arity comparisons and non-widening set ops
assert_type(s_2d_typed < df_idx, bool)
assert_type(df_idx < s_2d_typed, bool)
assert_type(s_2d_typed <= df_idx, bool)
assert_type(df_idx <= s_2d_typed, bool)
assert_type(s_2d_typed > df_idx, bool)
assert_type(df_idx > s_2d_typed, bool)
assert_type(s_2d_typed >= df_idx, bool)
assert_type(df_idx >= s_2d_typed, bool)
assert_type(s_2d_typed & df_idx, IndexSetND[tuple[str, int]])
assert_type(df_idx & s_2d_typed, IndexSetND[tuple[Hashable, ...]])
assert_type(s_2d_typed - df_idx, IndexSetND[tuple[str, int]])
assert_type(df_idx - s_2d_typed, IndexSetND[tuple[Hashable, ...]])
s_2d_typed &= df_idx
s_2d_typed -= df_idx
assert_type(s_2d_typed, IndexSetND[tuple[str, int]])
df_idx &= s_2d_typed
df_idx -= s_2d_typed
assert_type(df_idx, IndexSetND[tuple[Hashable, ...]])

# Positive checks: Sequence coercion, copy, 5D __le__, and 6D+/unknown-arity widening ops
assert_type(IndexSetND([[1, 2], [3, 4]]), IndexSetND[tuple[int, ...]])
assert_type(s_2d_typed.copy(), IndexSetND[tuple[str, int]])
assert_type(
    s_5d <= (IndexSet1D(['A']), IndexSet1D([1]), IndexSet1D([2]), IndexSet1D([3]), IndexSet1D([4])),
    bool,
)
s_6d = IndexSetND(_3d, _3d)
assert_type(s_6d + s_6d, IndexSetND[tuple[Hashable, ...]])
assert_type(s_6d | s_6d, IndexSetND[tuple[Hashable, ...]])
assert_type(s_6d ^ s_6d, IndexSetND[tuple[Hashable, ...]])
assert_type(s_6d.union(s_6d), IndexSetND[tuple[Hashable, ...]])
assert_type(s_6d.symmetric_difference(s_6d), IndexSetND[tuple[Hashable, ...]])
assert_type(s_2d_typed + df_idx, IndexSetND[tuple[Hashable, ...]])
assert_type(df_idx + s_2d_typed, IndexSetND[tuple[Hashable, ...]])
assert_type(s_2d_typed | df_idx, IndexSetND[tuple[Hashable, ...]])
assert_type(df_idx | s_2d_typed, IndexSetND[tuple[Hashable, ...]])
assert_type(s_2d_typed ^ df_idx, IndexSetND[tuple[Hashable, ...]])
assert_type(df_idx ^ s_2d_typed, IndexSetND[tuple[Hashable, ...]])
assert_type(s_2d_typed.union(df_idx), IndexSetND[tuple[Hashable, ...]])
assert_type(df_idx.union(s_2d_typed), IndexSetND[tuple[Hashable, ...]])
assert_type(s_2d_typed.symmetric_difference(df_idx), IndexSetND[tuple[Hashable, ...]])
assert_type(df_idx.symmetric_difference(s_2d_typed), IndexSetND[tuple[Hashable, ...]])

# Negative checks: Invalid squeeze calls (0-arg, full-tuple, and dynamic int on 2D-4D)
s_2d_typed.squeeze()  # type: ignore[call-overload]
s_2d_typed.squeeze(0, 1)  # type: ignore[call-overload]
s_3d_typed.squeeze(0, 1, 2)  # type: ignore[call-overload]
s_4d.squeeze(0, 1, 2, 3)  # type: ignore[call-overload]
s_2d_typed.squeeze(dim)  # type: ignore[call-overload]
s_3d_typed.squeeze(dim)  # type: ignore[call-overload]
s_4d.squeeze(dim)  # type: ignore[call-overload]

# Negative checks: Unhashable ND & 0/1-tuple invariant traps
IndexSetND([([1, 2], 'a')])  # type: ignore[type-var]
IndexSetND([()])  # type: ignore[deprecated]
IndexSetND([('a',)])  # type: ignore[deprecated]

# Negative checks: Cross-arity and ND-vs-1D comparisons & set ops
_ = s_2d_typed < s_3d_typed  # type: ignore[operator]
_ = s_2d_typed <= s_3d_typed  # type: ignore[operator]
_ = s_2d_typed > s_3d_typed  # type: ignore[operator]
_ = s_2d_typed >= s_3d_typed  # type: ignore[operator]
_ = s_2d_typed & s_3d_typed  # type: ignore[operator]
_ = s_2d_typed - s_3d_typed  # type: ignore[operator]
_s1_tmp = IndexSet1D(['A'])
_ = s_2d_typed < _s1_tmp  # type: ignore[operator]
_ = s_2d_typed & _s1_tmp  # type: ignore[operator]
# Fresh copies so that a failed in-place op doesn't change `s_2d_typed`'s inferred type
_s_tmp = s_2d_typed.copy()
_s_tmp &= s_3d_typed  # type: ignore[arg-type]
_s_tmp = s_2d_typed.copy()
_s_tmp -= s_3d_typed  # type: ignore[arg-type]
_s_tmp = s_2d_typed.copy()
_s_tmp &= _s1_tmp  # type: ignore[call-overload]

# Negative checks: Invalid wildcard patterns & 5D+ arity trap on 2D IndexSetND
s_2d_int = IndexSetND([1, 2], [3, 4])


# Deprecated overloads return `Never`; guard them so that subsequent code stays reachable
def _check() -> bool:
    return True


if _check():
    s_2d_int.subset('*', '*')  # type: ignore[deprecated]
s_2d_typed.subset('A')  # type: ignore[call-overload]
s_2d_typed.subset('A', 'wrong')  # type: ignore[call-overload]
s_2d_int.subset(1, 2, 3, 4, 5)  # type: ignore[call-overload]

# Negative checks: Wrong arity on <=
_ = s_2d_typed <= (IndexSet1D(['A']),)  # type: ignore[operator]
_ = s_5d <= (IndexSet1D(['A']),)  # type: ignore[operator]

# Negative checks: Heap-polluting += (needs a declared type; otherwise pyright/pyrefly fall
# back to the widening `__add__` and silently re-bind the variable)
s_2d_decl: IndexSetND[tuple[str, int]] = IndexSetND(['A', 'B'], [1, 2])
bad_nd: list[tuple[str, str]] = [('A', 'B')]
s_2d_decl += bad_nd  # type: ignore[arg-type]
