# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Add variable functionality."""

import pytest
import xpress as xp

from opti_extensions import IndexSet1D, IndexSetND, ParamDict1D, ParamDictND
from opti_extensions.xpress import addVariables
from tests.unit_tests._shared_var_funcs_tests import *  # noqa: F401, F403
from tests.unit_tests._shared_var_funcs_tests import SHARED_INDEXSET_CASES


@pytest.mark.parametrize('indexset', SHARED_INDEXSET_CASES)
@pytest.mark.parametrize(
    'vartype', [xp.continuous, xp.binary, xp.integer, xp.semicontinuous, xp.semiinteger]
)
def test_addVariables_pass(prob, prob_2, indexset, vartype, request):
    name = request.node.nodeid.split('/')[-1]

    one = addVariables(prob, indexset, vartype=vartype, name=name)
    repr_one = repr(dict(one))
    prob.reset()

    two = prob_2.addVariables(indexset, vartype=vartype, name=name)

    assert repr_one == repr(two)


@pytest.mark.parametrize(
    'indexset, paramdict',
    [
        (IndexSet1D(['A', 'B', 'C']), ParamDict1D({'A': 1, 'B': 1, 'C': 1})),
        (IndexSetND(range(2), range(2)), ParamDictND({(0, 0): 1, (0, 1): 1, (1, 0): 1, (1, 1): 1})),
    ],
)
@pytest.mark.parametrize('bound_type', ['lb', 'ub'])
def test_addVariables_paramdict_bound(prob, indexset, paramdict, bound_type, request):
    name = request.node.nodeid.split('/')[-1]

    bound_kwargs_1 = {bound_type: paramdict}
    one = addVariables(prob, indexset, vartype=xp.continuous, name=name, **bound_kwargs_1)
    repr_one = repr(dict(one))
    prob.reset()

    if bound_type == 'lb':
        two = {
            elem: prob.addVariable(
                name=f'{name}({elem})', lb=paramdict.get(elem, 0), vartype=xp.continuous
            )
            for elem in indexset
        }
    else:
        two = {
            elem: prob.addVariable(
                name=f'{name}({elem})', ub=paramdict.get(elem, xp.infinity), vartype=xp.continuous
            )
            for elem in indexset
        }

    assert repr_one == repr(two)


@pytest.mark.parametrize(
    'indexset',
    [
        IndexSet1D(['A', 'B']),
        IndexSetND(range(2), range(2)),
    ],
)
def test_addVariables_name_none_scalar(prob, indexset):
    v = addVariables(prob, indexset, name=None)
    assert v.value_name is None
    assert not any(var.name.startswith('None') for var in v.values())


def test_addVariables_name_none_paramdict(prob):
    nodes = IndexSet1D(['A', 'B'])
    pd = ParamDict1D({'A': 1, 'B': 2})
    v = addVariables(prob, nodes, name=None, lb=pd)
    assert v.value_name is None
    assert not any(var.name.startswith('None') for var in v.values())
