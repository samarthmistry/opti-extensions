# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Rich comparison methods of IndexSet1D & IndexSetND."""

import operator
from copy import deepcopy

import pytest

from opti_extensions import IndexSet1D, IndexSetND


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_0', 'set1d_01'),
        ('setNd_0', 'setNd_01'),
    ],
)
def test_set_is_lt(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert left < right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_emp', 'set1d_emp'),
        ('set1d_01', 'set1d_01'),
        ('set1d_012', 'set1d_01'),
        ('setNd_emp', 'setNd_emp'),
        ('setNd_01', 'setNd_01'),
        ('setNd_012', 'setNd_01'),
    ],
)
def test_set_not_lt(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert not left < right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_emp', 'set1d_emp'),
        ('set1d_0', 'set1d_01'),
        ('set1d_01', 'set1d_01'),
        ('setNd_emp', 'setNd_emp'),
        ('setNd_0', 'setNd_01'),
        ('setNd_01', 'setNd_01'),
    ],
)
def test_set_is_le(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert left <= right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_012', 'set1d_01'),
        ('setNd_012', 'setNd_01'),
    ],
)
def test_set_not_le(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert not left <= right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_emp', 'set1d_emp'),
        ('set1d_01', 'set1d_01'),
        ('setNd_emp', 'setNd_emp'),
        ('setNd_01', 'setNd_01'),
    ],
)
def test_set_is_eq(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert left == right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_0', 'set1d_01'),
        ('set1d_012', 'set1d_01'),
        ('setNd_0', 'setNd_01'),
        ('setNd_012', 'setNd_01'),
    ],
)
def test_set_not_eq(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert not left == right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_0', 'set1d_01'),
        ('set1d_012', 'set1d_01'),
        ('setNd_0', 'setNd_01'),
        ('setNd_012', 'setNd_01'),
    ],
)
def test_set_is_ne(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert left != right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_emp', 'set1d_emp'),
        ('set1d_01', 'set1d_01'),
        ('setNd_emp', 'setNd_emp'),
        ('setNd_01', 'setNd_01'),
    ],
)
def test_set_not_ne(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert not left != right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_012', 'set1d_01'),
        ('setNd_012', 'setNd_01'),
    ],
)
def test_set_is_gt(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert left > right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_emp', 'set1d_emp'),
        ('set1d_0', 'set1d_01'),
        ('set1d_01', 'set1d_01'),
        ('setNd_emp', 'setNd_emp'),
        ('setNd_0', 'setNd_01'),
        ('setNd_01', 'setNd_01'),
    ],
)
def test_set_not_gt(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert not left > right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_emp', 'set1d_emp'),
        ('set1d_01', 'set1d_01'),
        ('set1d_012', 'set1d_01'),
        ('setNd_emp', 'setNd_emp'),
        ('setNd_01', 'setNd_01'),
        ('setNd_012', 'setNd_01'),
    ],
)
def test_set_is_ge(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert left >= right


@pytest.mark.parametrize(
    '_left, _right',
    [
        ('set1d_0', 'set1d_01'),
        ('setNd_0', 'setNd_01'),
    ],
)
def test_set_not_ge(request, _left, _right):
    left = request.getfixturevalue(_left)
    right = request.getfixturevalue(_right) if _left != _right else deepcopy(left)
    assert not left >= right


@pytest.mark.parametrize(
    '_left, right',
    [
        ('set1d_01', [0, 1]),
        ('set1d_01', (0, 1)),
        ('set1d_01', {0, 1}),
        ('set1d_01', None),
        ('setNd_01', [(0, 0), (0, 1)]),
        ('setNd_01', ((0, 0), (0, 1))),
        ('setNd_01', {(0, 0), (0, 1)}),
        ('setNd_01', None),
    ],
)
def test_set_eq_ne_non_indexset_and_membership(request, _left, right):
    left = request.getfixturevalue(_left)
    assert not (left == right)
    assert left != right
    assert left in [None, right, left]


def test_set_eq_ne_different_dims():
    s1 = IndexSet1D([1, 2])
    s2 = IndexSetND([(1, 2)])
    s3 = IndexSetND([(1, 2, 3)])
    assert not (s1 == s2)
    assert s1 != s2
    assert not (s2 == s3)
    assert s2 != s3


@pytest.mark.parametrize(
    'op',
    [operator.lt, operator.le, operator.gt, operator.ge],
)
@pytest.mark.parametrize(
    '_left, right',
    [
        ('set1d_01', [0, 1]),
        ('set1d_01', (0, 1)),
        ('set1d_01', {0, 1}),
        ('setNd_01', [(0, 0), (0, 1)]),
        ('setNd_01', ((0, 0), (0, 1))),
        ('setNd_01', {(0, 0), (0, 1)}),
    ],
)
def test_set_ord_opr_invalid(request, _left, op, right):
    left = request.getfixturevalue(_left)
    with pytest.raises(TypeError):
        op(left, right)


@pytest.mark.parametrize(
    'op',
    [operator.lt, operator.le, operator.gt, operator.ge],
)
def test_setNd_ord_diff_arity_valerr(op):
    s2 = IndexSetND([(0, 0)])
    s3 = IndexSetND([(0, 0, 0)])
    with pytest.raises(ValueError):
        op(s2, s3)


@pytest.mark.parametrize(
    '_left, right',
    [
        ('setNd_0', (IndexSet1D([0, 1]), IndexSet1D([0, 1]))),
        ('setNd_01', (IndexSet1D([0, 1]), IndexSet1D([0, 1]))),
        ('setNd_012', (IndexSet1D([0, 1]), IndexSet1D([0, 1, 2]))),
        ('setNd_0', (IndexSet1D([0]), IndexSet1D([0, 1]))),
        ('setNd_012', (IndexSet1D([0]), IndexSet1D([0, 1, 2]))),
        ('setNd_int_cmb2', (IndexSet1D([0, 1]), IndexSet1D([0, 1]))),
        ('setNd_int_cmb2', (IndexSet1D(range(9)), IndexSet1D(range(9)))),
    ],
)
def test_set_is_le_sparse(request, _left, right):
    left = request.getfixturevalue(_left)
    assert left <= right


@pytest.mark.parametrize(
    '_left, right',
    [
        ('setNd_01', (IndexSet1D([0, 1]), IndexSet1D([0]))),
        ('setNd_012', (IndexSet1D([0, 1]), IndexSet1D([0, 1]))),
        ('setNd_int_cmb3', (IndexSet1D([0]), IndexSet1D([0]), IndexSet1D([0]))),
        ('setNd_int_cmb3', (IndexSet1D([0]), IndexSet1D([0, 1]), IndexSet1D([0]))),
    ],
)
def test_set_not_le_sparse(request, _left, right):
    left = request.getfixturevalue(_left)
    assert not left <= right


@pytest.mark.parametrize(
    '_left, right',
    [
        ('setNd_01', (IndexSet1D([0, 1]),)),
        ('setNd_01', (IndexSet1D([0, 1]), IndexSet1D([0, 1]), IndexSet1D([0, 1]))),
    ],
)
def test_set_is_le_sparse_len_valerr(request, _left, right):
    left = request.getfixturevalue(_left)
    with pytest.raises(ValueError):
        _ = left <= right


@pytest.mark.parametrize(
    '_left, right',
    [
        ('setNd_emp', (IndexSet1D([0, 1]),)),
        ('setNd_emp', (IndexSet1D([0, 1]), IndexSet1D([0, 1]))),
        ('setNd_emp', (IndexSet1D([0, 1]), IndexSet1D([0, 1]), IndexSet1D([0, 1]))),
    ],
)
def test_set_is_le_sparse_emp_lkperr(request, _left, right):
    left = request.getfixturevalue(_left)
    with pytest.raises(LookupError):
        _ = left <= right
