# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Functions to add variable(s) to an xpress problem."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Literal

import xpress as xp

from .._index_sets import IndexSet1D, IndexSetBase, IndexSetND
from .._param_dicts import ParamDict1D, ParamDictND
from .._typing import (
    AttrT,
    Elem1DT,
    ElemNDT,
    ElemNDU,
    ElemT,
    LbParamT,
    ParamT,
    ThresholdParamT,
    UbParamT,
)
from ._var_dicts import VarDict1D, VarDictND


def _paramdictNd_as_attr(
    indexset: IndexSetND[ElemNDT],
    attr: ParamDictND[ElemNDU, ParamT],
    attr_type: Literal['lb', 'ub', 'threshold'],
) -> ParamDictND[ElemNDU, ParamT]:
    """Use ParamDictND as xpress variable attribute.

    Parameters
    ----------
    indexset : IndexSetND
        Index-set for defining the variables.
    attr : ParamDictND
        ParamDict to be used as the attribute.
    attr_type : str
        Attribute type, ``'lb'`` or ``'ub'`` or ``'threshold'``.

    Returns
    -------
    ParamDictND
        ParamDictND that can be used as xpress variable attribute for the `problem.addVariables`
        method.

    Raises
    ------
    ValueError
        ParamDict keys and indexset have tuple elements of different lengths.
    """
    if not attr or attr._tuplelen == indexset._tuplelen:
        return attr
    else:
        raise ValueError(f'{attr_type} keys and indexset have tuple elements of different lengths')


def _preprocess_attr(
    indexset: IndexSet1D[Elem1DT] | IndexSetND[ElemNDT],
    attr: AttrT,
    attr_type: Literal['lb', 'ub', 'threshold'],
) -> AttrT:
    """Preprocess xpress variable attribute.

    Parameters
    ----------
    indexset : IndexSet1D or IndexSetND
        Index-set for defining the variables.
    attr : int or float or Mapping or ParamDict
        Variable attribute.
    attr_type : str
        Attribute type, ``'lb'`` or ``'ub'`` or ``'threshold'``.

    Returns
    -------
    int or float or Mapping or ParamDict
        Xpress variable attribute for the `problem.addVariables` method.

    Raises
    ------
    ValueError
        ParamDict keys and indexset have tuple elements of different lengths.
    TypeError
        If paramdict is ParamDictND and indexset is IndexSet1D, or vice versa.
    """
    # Validate if ParamDict is used as variable attribute
    if isinstance(attr, ParamDict1D):
        if isinstance(indexset, IndexSet1D):
            return attr
        else:
            raise TypeError(f'`{attr_type}` should be ParamDictND when indexset is IndexSetND')
    elif isinstance(attr, ParamDictND):
        if isinstance(indexset, IndexSetND):
            _paramdictNd_as_attr(indexset, attr, attr_type)
            return attr
        else:
            raise TypeError(f'`{attr_type}` should be ParamDict1D when indexset is IndexSet1D')
    # Let xpress handle everything else, so return as is
    else:
        return attr


def _add_vars_elemwise(
    problem: xp.problem,
    indexset: IndexSetBase[ElemT],
    name: str | None,
    lb: int | float | Mapping[Any, int | float],
    ub: int | float | Mapping[Any, int | float],
    threshold: int | float | Mapping[Any, int | float],
    vartype: int,
) -> dict[ElemT, xp.var]:
    """Add variables element-by-element to the xpress problem.

    Parameters
    ----------
    problem : xpress.problem
        Xpress problem.
    indexset : IndexSetBase
        Index-set for defining the variables.
    name : str or None
        Variable name prefix.
    lb : int or float or Mapping
        Lower bound.
    ub : int or float or Mapping
        Upper bound.
    threshold : int or float or Mapping
        Threshold.
    vartype : int
        Variable type.

    Returns
    -------
    dict
        Dictionary mapping elements to xpress variables.
    """
    return {
        elem: problem.addVariable(
            name=f'{name}({elem})' if name is not None else None,
            lb=lb if isinstance(lb, int | float) else lb.get(elem, 0),
            ub=ub if isinstance(ub, int | float) else ub.get(elem, xp.infinity),
            threshold=(threshold if isinstance(threshold, int | float) else threshold.get(elem, 1)),
            vartype=vartype,
        )
        for elem in indexset
    }


def addVariables(
    problem: xp.problem,
    indexset: IndexSet1D[Elem1DT] | IndexSetND[ElemNDT],
    name: str | None = 'x',
    lb: int
    | float
    | ParamDict1D[Any, LbParamT]
    | ParamDictND[Any, LbParamT]
    | Mapping[Any, int | float] = 0,
    ub: int
    | float
    | ParamDict1D[Any, UbParamT]
    | ParamDictND[Any, UbParamT]
    | Mapping[Any, int | float] = xp.infinity,
    threshold: int
    | float
    | ParamDict1D[Any, ThresholdParamT]
    | ParamDictND[Any, ThresholdParamT]
    | Mapping[Any, int | float] = 1,
    vartype: int = xp.continuous,
) -> VarDict1D[Elem1DT] | VarDictND[ElemNDT]:
    """Create and add multiple variables (corresponding to an index-set) to the xpress problem.

    This function extends xpress's `problem.addVariables` method by wrapping it and returning
    VarDict1D/VarDictND data structures - that can efficiently sum subsets of variables with
    a user-friendly syntax based on wildcard patterns.

    Parameters
    ----------
    problem : xpress.problem
        Xpress problem.
    indexset : IndexSet1D or IndexSetND
        Index-set for defining the variables. The ``name``/``names`` attribute of
        IndexSet1D/IndexSetND will be set as the ``key_name``/``key_names`` attribute of
        VarDict1D/VarDictND.
    name : str, optional
        Variable name, by default ``'x'``. It will also be used as the ``value_name`` attribute of
        VarDict1D/VarDictND.
    lb : int or float or dict or ParamDict, optional
        Lower bound, in one of the following forms:

        * A number - if all variables share the same lower bound.
        * A dict/ParamDict - with keys following the same structure as the index-set elements and
          values representing the lower bound; will fallback to the default for index-set elements
          not found in dict/ParamDict keys.

        Default is ``0.0``.
    ub : int or float or dict or ParamDict, optional
        Upper bound, in one of the following forms:

        * A number - if all variables share the same upper bound.
        * A dict/ParamDict - with keys following the same structure as the index-set elements and
          values representing the upper bound; will fallback to the default for index-set elements
          not found in dict/ParamDict keys.

        Default is ``1.0`` for binary variable type and ``infinity`` for other types.
    threshold : int or float or dict or ParamDict, optional
        Threshold, in one of the following forms:

        * A number - if all variables share the same threshold.
        * A dict/ParamDict - with keys following the same structure as the index-set elements and
          values representing the threshold; will fallback to the default for index-set
          elements not found in dict/ParamDict keys.

        Only applies to semi-continuous, semi-integer, and partially integer variables; it must be
        between its lower and its upper bound. Default is ``1``.
    vartype : int, optional
        Variable type, in one of the following forms:

        * ``xpress.continuous``
        * ``xpress.binary``
        * ``xpress.integer``
        * ``xpress.semicontinuous``
        * ``xpress.semiinteger``
        * ``xpress.partiallyinteger``

        Default is ``xpress.continuous``.

    Returns
    -------
    VarDict1D or VarDictND

    Raises
    ------
    TypeError
        If `problem` is not an xpress.problem, or `indexset` is neither IndexSet1D nor IndexSetND,
        or a ParamDict attribute does not match the index-set dimensionality.
    ValueError
        If the index-set is empty, or a ParamDictND attribute and the index-set have tuple
        elements of different lengths.

    Examples
    --------
    Create xpress problem:

    >>> import xpress as xp
    >>> import warnings
    >>> warnings.filterwarnings('ignore', category=xp.LicenseWarning)

    >>> prob = xp.problem()

    Create index-sets:

    >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')
    >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

    Add variables:

    >>> node_select = addVariables(prob, nodes, name='select', vartype=xp.binary)
    >>> node_select
    VarDict1D: node -> select
    {'A': select(A), 'B': select(B), 'C': select(C)}

    >>> arc_flow = addVariables(prob, arcs, name='flow', ub=10, vartype=xp.continuous)
    >>> arc_flow
    VarDictND: (ori, des) -> flow
    {('A', 'B'): flow(('A', 'B')),
     ('B', 'C'): flow(('B', 'C')),
     ('C', 'B'): flow(('C', 'B'))}
    """
    if not isinstance(problem, xp.problem):
        raise TypeError('`problem` should be xp.problem')
    if not isinstance(indexset, IndexSet1D) and not isinstance(indexset, IndexSetND):
        raise TypeError('`indexset` should be either IndexSet1D or IndexSetND')
    if not indexset:
        raise ValueError(f'{indexset.__class__.__name__} is empty')

    value_name = name if isinstance(name, str) else None

    if (
        isinstance(lb, int | float)
        and isinstance(ub, int | float)
        and isinstance(threshold, int | float)
    ):
        xp_name = '' if name is None else name
        if isinstance(indexset, IndexSet1D):
            xp_var_dict_1d = problem.addVariables(
                indexset, name=xp_name, lb=lb, ub=ub, threshold=threshold, vartype=vartype
            )
            return VarDict1D._create(
                xp_var_dict_1d, indexset, problem=problem, vartype=vartype, value_name=value_name
            )
        xp_var_dict_nd = problem.addVariables(
            indexset, name=xp_name, lb=lb, ub=ub, threshold=threshold, vartype=vartype
        )
        return VarDictND._create(
            xp_var_dict_nd, indexset, problem=problem, vartype=vartype, value_name=value_name
        )

    lb = _preprocess_attr(indexset, lb, 'lb')
    ub = _preprocess_attr(indexset, ub, 'ub')
    threshold = _preprocess_attr(indexset, threshold, 'threshold')

    if isinstance(indexset, IndexSet1D):
        xp_var_dict_1d = _add_vars_elemwise(
            problem,
            indexset,
            name,
            lb,
            ub,
            threshold,
            vartype,
        )
        return VarDict1D._create(
            xp_var_dict_1d, indexset, problem=problem, vartype=vartype, value_name=value_name
        )
    xp_var_dict_nd = _add_vars_elemwise(
        problem,
        indexset,
        name,
        lb,
        ub,
        threshold,
        vartype,
    )
    return VarDictND._create(
        xp_var_dict_nd, indexset, problem=problem, vartype=vartype, value_name=value_name
    )
