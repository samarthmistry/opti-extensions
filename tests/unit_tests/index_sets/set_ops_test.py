# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Set operation methods of IndexSet1D & IndexSetND."""

import pytest

from opti_extensions import IndexSet1D, IndexSetND

from ..helper_indexset import assert_not_mutated, assert_sets_same


@pytest.mark.parametrize('cls', ['IS', list, set, dict.fromkeys])
@pytest.mark.parametrize(
    '_input, _other, expected',
    [
        ('set1d_emp', 'set1d_01', True),
        ('set1d_0', 'set1d_01', False),
        ('set1d_345', 'set1d_01', True),
        ('setNd_emp', 'setNd_01', True),
        ('setNd_0', 'setNd_01', False),
        ('setNd_345', 'setNd_01', True),
    ],
)
def test_set_disjoint_pass(cls, request, _input, _other, expected):
    input, other = request.getfixturevalue(_input), request.getfixturevalue(_other)
    if cls != 'IS':
        other = cls(other)
    assert input.isdisjoint(other) is expected


@pytest.mark.parametrize('_input', ['set1d_emp', 'setNd_emp', 'set1d_0', 'setNd_0'])
@pytest.mark.parametrize('other', [0.0, 123, None])
def test_set_disjoint_typerr(request, _input, other):
    input = request.getfixturevalue(_input)
    with pytest.raises(TypeError):
        input.isdisjoint(other)


set_op_test_cases = [
    ('set1d_emp', 'set1d_01', 'set1d_01', 'set1d_emp', 'set1d_emp', 'set1d_01'),
    ('set1d_0', 'set1d_01', 'set1d_01', 'set1d_0', 'set1d_emp', IndexSet1D([1])),
    ('set1d_01', 'set1d_01', 'set1d_01', 'set1d_01', 'set1d_emp', 'set1d_emp'),
    (
        'set1d_345',
        'set1d_01',
        IndexSet1D([0, 1, 3, 4, 5]),
        'set1d_emp',
        'set1d_345',
        IndexSet1D([0, 1, 3, 4, 5]),
    ),
    ('set1d_345', 'set1d_emp', 'set1d_345', 'set1d_emp', 'set1d_345', 'set1d_345'),
    ('setNd_emp', 'setNd_01', 'setNd_01', 'setNd_emp', 'setNd_emp', 'setNd_01'),
    ('setNd_0', 'setNd_01', 'setNd_01', 'setNd_0', 'setNd_emp', IndexSetND([(0, 1)])),
    ('setNd_01', 'setNd_01', 'setNd_01', 'setNd_01', 'setNd_emp', 'setNd_emp'),
    (
        'setNd_345',
        'setNd_01',
        IndexSetND([(0, 0), (0, 1), (0, 3), (0, 4), (0, 5)]),
        'setNd_emp',
        'setNd_345',
        IndexSetND([(0, 0), (0, 1), (0, 3), (0, 4), (0, 5)]),
    ),
    ('setNd_345', 'setNd_emp', 'setNd_345', 'setNd_emp', 'setNd_345', 'setNd_345'),
]


@pytest.mark.parametrize('cls', ['IS', list, set, dict.fromkeys])
@pytest.mark.parametrize(
    '_input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff', set_op_test_cases
)
def test_set_methods(
    request, cls, _input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff
):
    input, other = request.getfixturevalue(_input), request.getfixturevalue(_other)
    if cls != 'IS':
        other = cls(other)

    exp_union = request.getfixturevalue(_exp_union) if isinstance(_exp_union, str) else _exp_union
    exp_intscn = (
        request.getfixturevalue(_exp_intscn) if isinstance(_exp_intscn, str) else _exp_intscn
    )
    exp_diff = request.getfixturevalue(_exp_diff) if isinstance(_exp_diff, str) else _exp_diff
    exp_symdiff = (
        request.getfixturevalue(_exp_symdiff) if isinstance(_exp_symdiff, str) else _exp_symdiff
    )

    assert input.union(other) == exp_union
    assert input.intersection(other) == exp_intscn
    assert input.difference(other) == exp_diff
    assert input.symmetric_difference(other) == exp_symdiff

    name_attr = 'name' if isinstance(input, IndexSet1D) else 'names'

    assert getattr(input.union(other), name_attr) == getattr(exp_union, name_attr)
    assert getattr(input.intersection(other), name_attr) == getattr(exp_intscn, name_attr)
    assert getattr(input.difference(other), name_attr) == getattr(exp_diff, name_attr)
    assert getattr(input.symmetric_difference(other), name_attr) == getattr(exp_symdiff, name_attr)


@pytest.mark.parametrize(
    '_input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff', set_op_test_cases
)
def test_set_operators_pass(
    request, _input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff
):
    input, other = request.getfixturevalue(_input), request.getfixturevalue(_other)
    exp_union = request.getfixturevalue(_exp_union) if isinstance(_exp_union, str) else _exp_union
    exp_intscn = (
        request.getfixturevalue(_exp_intscn) if isinstance(_exp_intscn, str) else _exp_intscn
    )
    exp_diff = request.getfixturevalue(_exp_diff) if isinstance(_exp_diff, str) else _exp_diff
    exp_symdiff = (
        request.getfixturevalue(_exp_symdiff) if isinstance(_exp_symdiff, str) else _exp_symdiff
    )

    assert input | other == exp_union
    assert input & other == exp_intscn
    assert input - other == exp_diff
    assert input ^ other == exp_symdiff

    name_attr = 'name' if isinstance(input, IndexSet1D) else 'names'

    assert getattr(input.union(other), name_attr) == getattr(exp_union, name_attr)
    assert getattr(input.intersection(other), name_attr) == getattr(exp_intscn, name_attr)
    assert getattr(input.difference(other), name_attr) == getattr(exp_diff, name_attr)
    assert getattr(input.symmetric_difference(other), name_attr) == getattr(exp_symdiff, name_attr)


@pytest.mark.parametrize('cls', [list, set, dict.fromkeys])
@pytest.mark.parametrize(
    '_input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff', set_op_test_cases
)
def test_set_operators_typerr(
    request, cls, _input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff
):
    input, other = request.getfixturevalue(_input), cls(request.getfixturevalue(_other))

    with pytest.raises(TypeError):
        _ = input | other
    with pytest.raises(TypeError):
        _ = input & other
    with pytest.raises(TypeError):
        _ = input - other
    with pytest.raises(TypeError):
        _ = input ^ other


@pytest.mark.parametrize(
    '_input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff', set_op_test_cases
)
def test_set_union_inplace_pass(
    request, _input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff
):
    input, other = request.getfixturevalue(_input), request.getfixturevalue(_other)
    exp_union = request.getfixturevalue(_exp_union) if isinstance(_exp_union, str) else _exp_union

    input |= other
    assert input == exp_union


@pytest.mark.parametrize(
    '_input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff', set_op_test_cases
)
def test_set_intersection_inplace_pass(
    request, _input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff
):
    input, other = request.getfixturevalue(_input), request.getfixturevalue(_other)
    exp_intscn = (
        request.getfixturevalue(_exp_intscn) if isinstance(_exp_intscn, str) else _exp_intscn
    )

    input &= other
    assert input == exp_intscn


@pytest.mark.parametrize(
    '_input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff', set_op_test_cases
)
def test_set_difference_inplace_pass(
    request, _input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff
):
    input, other = request.getfixturevalue(_input), request.getfixturevalue(_other)
    exp_diff = request.getfixturevalue(_exp_diff) if isinstance(_exp_diff, str) else _exp_diff

    input -= other
    assert input == exp_diff


@pytest.mark.parametrize(
    '_input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff', set_op_test_cases
)
def test_set_symdifference_inplace_pass(
    request, _input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff
):
    input, other = request.getfixturevalue(_input), request.getfixturevalue(_other)
    exp_symdiff = (
        request.getfixturevalue(_exp_symdiff) if isinstance(_exp_symdiff, str) else _exp_symdiff
    )

    input ^= other
    assert input == exp_symdiff


@pytest.mark.parametrize('cls', [list, set, dict.fromkeys])
@pytest.mark.parametrize(
    '_input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff', set_op_test_cases
)
def test_set_set_operator_inplace_typerr(
    request, cls, _input, _other, _exp_union, _exp_intscn, _exp_diff, _exp_symdiff
):
    input, other = request.getfixturevalue(_input), cls(request.getfixturevalue(_other))

    with pytest.raises(TypeError), assert_not_mutated(input):
        input |= other
    with pytest.raises(TypeError), assert_not_mutated(input):
        input &= other
    with pytest.raises(TypeError), assert_not_mutated(input):
        input -= other
    with pytest.raises(TypeError), assert_not_mutated(input):
        input ^= other


@pytest.mark.parametrize('op', ['__ior__', '__iand__', '__isub__', '__ixor__'])
def test_tupleset_inplace_set_ops_clear_cache_and_tuplelen(op):
    ts = IndexSetND([(0, 0), (0, 1)])
    assert ts.subset(0, '*') == [(0, 0), (0, 1)]
    assert (0,) in ts._index_groups

    other = IndexSetND([(0, 0), (0, 1)]) if op in ('__isub__', '__ixor__') else IndexSetND()
    getattr(ts, op)(other)

    assert not ts._index_groups
    if not ts:
        assert ts._tuplelen is None
        # Can now append a 3-tuple since the set was emptied
        ts.append((1, 2, 3))
        assert ts == IndexSetND([(1, 2, 3)])


@pytest.mark.parametrize(
    'factory, elems_a, elems_b, exp_intscn, exp_diff, exp_union, exp_symdiff',
    [
        (
            IndexSet1D,
            ['C', 'A', 'B'],
            ['B', 'D', 'A', 'E'],
            ['A', 'B'],
            ['C'],
            ['C', 'A', 'B', 'D', 'E'],
            ['C', 'D', 'E'],
        ),
        (
            IndexSetND,
            [('C', 3), ('A', 1), ('B', 2)],
            [('B', 2), ('D', 4), ('A', 1), ('E', 5)],
            [('A', 1), ('B', 2)],
            [('C', 3)],
            [('C', 3), ('A', 1), ('B', 2), ('D', 4), ('E', 5)],
            [('C', 3), ('D', 4), ('E', 5)],
        ),
    ],
)
def test_set_ops_preserve_order(
    factory, elems_a, elems_b, exp_intscn, exp_diff, exp_union, exp_symdiff
):
    a = factory(elems_a)
    b = factory(elems_b)

    assert_sets_same(a.intersection(b), factory(exp_intscn))
    assert_sets_same(a.difference(b), factory(exp_diff))
    assert_sets_same(a.union(b), factory(exp_union))
    assert_sets_same(a.symmetric_difference(b), factory(exp_symdiff))

    assert_sets_same(a & b, factory(exp_intscn))
    assert_sets_same(a - b, factory(exp_diff))
    assert_sets_same(a | b, factory(exp_union))
    assert_sets_same(a ^ b, factory(exp_symdiff))

    for op_name, exp in [
        ('__iand__', exp_intscn),
        ('__isub__', exp_diff),
        ('__ior__', exp_union),
        ('__ixor__', exp_symdiff),
    ]:
        target = factory(elems_a)
        getattr(target, op_name)(b)
        assert_sets_same(target, factory(exp))


@pytest.mark.parametrize(
    'factory, elems',
    [
        (IndexSet1D, ['C', 'A', 'B']),
        (IndexSetND, [('C', 3), ('A', 1), ('B', 2)]),
    ],
)
def test_set_ops_self_aliasing(factory, elems):
    for op_name, expected in [
        ('__iand__', elems),
        ('__ior__', elems),
        ('__isub__', []),
        ('__ixor__', []),
    ]:
        s = factory(elems)
        getattr(s, op_name)(s)
        assert_sets_same(s, factory(expected))
        if not expected and factory is IndexSetND:
            assert s._tuplelen is None


def test_tupleset_empty_lhs_binary_set_ops_do_not_leak_tuplelen():
    other = IndexSetND([(1, 2), (3, 4)])
    for op_name, expected in [
        ('__and__', IndexSetND()),
        ('__or__', other),
        ('__sub__', IndexSetND()),
        ('__xor__', other),
    ]:
        empty = IndexSetND()
        res = getattr(empty, op_name)(other)
        assert_sets_same(res, expected)
        assert empty._tuplelen is None
        empty.append((1, 2, 3))
        assert_sets_same(empty, IndexSetND([(1, 2, 3)]))


def test_tupleset_cross_arity_set_ops():
    s2d = IndexSetND([(1, 2), (3, 4)])
    s3d = IndexSetND([(1, 2, 3)])

    for method in ('intersection', 'difference'):
        with pytest.raises(ValueError):
            getattr(s2d, method)(s3d)

    for op in (
        '__and__',
        '__or__',
        '__sub__',
        '__xor__',
        '__iand__',
        '__ior__',
        '__isub__',
        '__ixor__',
    ):
        with pytest.raises(ValueError):
            getattr(IndexSetND([(1, 2)]), op)(s3d)

    # Raw mismatched-arity iterable works in intersection/difference
    assert_sets_same(s2d.intersection([(1, 2, 3)]), IndexSetND())
    assert_sets_same(s2d.difference([(1, 2, 3)]), s2d)
