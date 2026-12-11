# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""VarDict data structures."""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from typing import Any, Literal, cast, final

import docplex.mp.dvar as _dvar
from docplex.mp.dvar import Var
from docplex.mp.linear import LinearExpr, ZeroExpr
from docplex.mp.model import Model
from docplex.mp.quad import QuadExpr
from docplex.mp.vartype import VarType
from typing_extensions import Never, Unpack, deprecated

from .._dict_mixins import Dict1DMixin
from .._index_sets import IndexSet1D, IndexSetBase, IndexSetND
from .._param_dicts import ParamDict1D, ParamDictND
from .._typing import (
    Elem1DT,
    ElemNDT,
    ElemT,
    ParamT,
    Ts,
)
from .._var_dict_base import (
    VarDictBase,
    VarDictNDMixin,
    _iter_dot_pairs,
    _validate_for_dot_1d,
    _validate_for_dot_Nd,
)


class VarDictCore(VarDictBase[ElemT, _dvar.Var]):
    """Base class for custom mappings to define DOcplex model variables.

    Provides runtime type checks to ensure variables are `docplex.mp.dvar.Var` objects.

    Parameters
    ----------
    docpx_var_dict : dict or VarDict
        Mapping of variable objects associated with the DOcplex model.
    indexset : IndexSetBase
        Keys of mapping encapsulated in an IndexSet.
    model : docplex.mp.model.Model
        DOcplex model associated with the variable objects.
    vartype : docplex.mp.vartype.VarType
        Type corresponding to the variable objects.

    Raises
    ------
    TypeError
        If `docpx_var_dict` is not a dict or VarDict, or if any value is not a
        `docplex.mp.dvar.Var` object.
    ValueError
        If `docpx_var_dict` is empty, or if the elements of `indexset` and the keys of
        `docpx_var_dict` are not the same.
    """

    __slots__ = ('_model', '_vartype')

    def __init__(
        self,
        docpx_var_dict: Mapping[ElemT, Var],
        /,
        *,
        indexset: IndexSetBase[ElemT],
        model: Model,
        vartype: VarType,
    ) -> None:
        self._validate_docpx_var_dict(docpx_var_dict)

        self._model = model
        self._vartype = vartype

        super().__init__(docpx_var_dict, indexset)

    @property
    def model(self) -> Model:
        """The DOcplex model associated with the variables.

        Returns
        -------
        docplex.mp.model.Model
        """
        return self._model

    @property
    def vartype(self) -> VarType:
        """The DOcplex VarType corresponding to the variables.

        Returns
        -------
        DOcplex variable type (subclass of docplex.mp.vartype.VarType)
        """
        return self._vartype

    @staticmethod
    def _validate_docpx_var_dict(docpx_var_dict: Mapping[ElemT, Var]) -> None:
        """Validate that the input is a populated dict or VarDict of DOcplex variables.

        Parameters
        ----------
        docpx_var_dict : dict or VarDict
            Input mapping for VarDict.

        Raises
        ------
        TypeError
            If the input is not a dict or VarDict.
        ValueError
            If the input is empty.
        TypeError
            If any of the values is not a `docplex.mp.dvar.Var` object.
        """
        if not isinstance(docpx_var_dict, (dict, VarDictBase)):
            raise TypeError('input should be a dict')
        if not docpx_var_dict:
            raise ValueError('dict should be populated')
        if any(not isinstance(x, Var) for x in docpx_var_dict.values()):
            raise TypeError('dict values should be docplex.mp.dvar.Var objects')


@final
class VarDict1D(VarDictCore[Elem1DT], Dict1DMixin[Elem1DT, _dvar.Var]):
    """Custom mappings to define DOcplex model variables with 1-dim scalar keys.

    Notes
    -----
    This class is not meant to be instantiated directly; ``VarDict1D`` is built through
    :func:`opti_extensions.docplex.add_variables`.
    """

    __slots__ = ('_key_name', '_value_name')

    @deprecated(
        'This class is not meant to be instantiated; VarDict1D is built through the '
        'opti_extensions.docplex.add_variables function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDict1D[Elem1DT]:
        raise TypeError(
            'This class is not meant to be instantiated; VarDict1D is built through the '
            'opti_extensions.docplex.add_variables function'
        )

    @classmethod
    def _create(
        cls,
        docpx_var_dict: Mapping[Elem1DT, Var],
        indexset: IndexSet1D[Elem1DT],
        /,
        *,
        model: Model,
        vartype: VarType,
        value_name: str | None = None,
    ) -> VarDict1D[Elem1DT]:
        # Private method to construct VarDict1D
        instance = object.__new__(cls)
        instance.key_name = indexset.name
        instance.value_name = value_name
        VarDictCore[Elem1DT].__init__(
            instance, docpx_var_dict, indexset=indexset, model=model, vartype=vartype
        )
        return instance

    def lookup(self, key: Elem1DT) -> Var | Literal[0]:
        """Get the variable for the specified key, or zero if it is not found.

        Parameters
        ----------
        key : key

        Returns
        -------
        docplex.mp.dvar.Var or ``0``

        Examples
        --------
        Create DOcplex model:

        >>> from docplex.mp.model import Model
        >>> mdl = Model()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.docplex import add_variables
        >>> node_select = add_variables(mdl, nodes, 'B', name='node-select')

        Lookup for keys:

        >>> node_select.lookup('A')
        docplex.mp.Var(type=B,name='node-select_A')

        >>> node_select.lookup('Z')
        0
        """
        return super().lookup(key)

    def sum(self) -> LinearExpr:
        """Sum all variables in an expression.

        Returns
        -------
        docplex.mp.linear.LinearExpr

        Examples
        --------
        Create DOcplex model:

        >>> from docplex.mp.model import Model
        >>> mdl = Model()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.docplex import add_variables
        >>> node_select = add_variables(mdl, nodes, 'B', name='node-select')

        Sum all variables:

        >>> node_select.sum()
        docplex.mp.LinearExpr(node-select_A+node-select_B+node-select_C)
        """
        # Non-empty VarDict1D guarantees LinearExpr (never ZeroExpr), which Pyrefly
        # infers from docplex source
        return cast('LinearExpr', self.model.sum_vars_all_different(self.values()))

    def sum_squares(self) -> QuadExpr:
        """Sum squares of all variables in an expression.

        Returns
        -------
        docplex.mp.quad.QuadExpr

        Examples
        --------
        Create DOcplex model:

        >>> from docplex.mp.model import Model
        >>> mdl = Model()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.docplex import add_variables
        >>> node_select = add_variables(mdl, nodes, 'B', name='node-select')

        Sum squares of all variables:

        >>> node_select.sum_squares()
        docplex.mp.quad.QuadExpr(node-select_A^2+node-select_B^2+node-select_C^2)
        """
        res: QuadExpr = self.model.sumsq(self.values())
        return res

    def dot(self, paramdict: ParamDict1D[Any, ParamT]) -> LinearExpr | ZeroExpr:
        """Sum the products of variables with corresponding coef from ParamDict1D, in an expression.

        Skips keys not found in the ParamDict1D (effectively treating missing coefs as zero).

        Equivalent to::

          model.sum(paramdict[k] * v for k, v in vardict.items() if k in paramdict)

        Parameters
        ----------
        paramdict : ParamDict1D
            ParamDict1D to be used for dot product.

        Returns
        -------
        docplex.mp.linear.LinearExpr or docplex.mp.linear.ZeroExpr

        Raises
        ------
        TypeError
            If the paramdict is not an instance of ParamDict1D.

        Notes
        -----
        This method is equivalent to using the matrix multiplication operator ``@``.

        Both ``ParamDict1D @ VarDict1D`` and ``VarDict1D @ ParamDict1D`` will also produce the same
        result.

        Examples
        --------
        Create DOcplex model:

        >>> from docplex.mp.model import Model
        >>> mdl = Model()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.docplex import add_variables
        >>> node_select = add_variables(mdl, nodes, 'B', name='node-select')

        Define parameter:

        >>> from opti_extensions import ParamDict1D
        >>> fixed_cost = ParamDict1D({'A': 100, 'B': 200})

        Compute dot product (three alternative ways):

        >>> node_select.dot(fixed_cost)
        docplex.mp.LinearExpr(100node-select_A+200node-select_B)

        >>> fixed_cost @ node_select
        docplex.mp.LinearExpr(100node-select_A+200node-select_B)

        >>> node_select @ fixed_cost
        docplex.mp.LinearExpr(100node-select_A+200node-select_B)
        """
        _validate_for_dot_1d(paramdict)
        res: LinearExpr | ZeroExpr = self.model.sum(
            c * v for c, v in _iter_dot_pairs(self._data, paramdict._data)
        )
        return res

    def __matmul__(self, paramdict: ParamDict1D[Any, ParamT]) -> LinearExpr | ZeroExpr:
        if not isinstance(paramdict, ParamDict1D):
            return NotImplemented
        return self.dot(paramdict)

    def __rmatmul__(self, paramdict: ParamDict1D[Any, ParamT]) -> LinearExpr | ZeroExpr:
        if not isinstance(paramdict, ParamDict1D):
            return NotImplemented
        return self.dot(paramdict)


@final
class VarDictND(VarDictCore[ElemNDT], VarDictNDMixin[ElemNDT, _dvar.Var]):
    """Custom mappings to define DOcplex model variables with N-dim tuple keys.

    Notes
    -----
    This class is not meant to be instantiated directly; ``VarDictND`` is built through
    :func:`opti_extensions.docplex.add_variables`.
    """

    __slots__ = ('_key_names', '_value_name', '_tuplelen', '_index_groups', '_value_groups')

    @deprecated(
        'This class is not meant to be instantiated; VarDictND is built through the '
        'opti_extensions.docplex.add_variables function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDictND[ElemNDT]:
        raise TypeError(
            'This class is not meant to be instantiated; VarDictND is built through the '
            'opti_extensions.docplex.add_variables function'
        )

    @classmethod
    def _create(
        cls,
        docpx_var_dict: Mapping[ElemNDT, Var],
        indexset: IndexSetND[ElemNDT],
        /,
        *,
        model: Model,
        vartype: VarType,
        value_name: str | None = None,
    ) -> VarDictND[ElemNDT]:
        # Private method to construct VarDictND
        instance = object.__new__(cls)
        instance.key_names = indexset.names
        instance.value_name = value_name
        instance._tuplelen = indexset._tuplelen
        instance._index_groups = {}
        instance._value_groups = {}
        VarDictCore[ElemNDT].__init__(
            instance, docpx_var_dict, indexset=indexset, model=model, vartype=vartype
        )
        return instance

    def lookup(self: VarDictND[tuple[Unpack[Ts]]], *key: Unpack[Ts]) -> Var | Literal[0]:
        """Get the variable for the specified key, or zero if it is not found.

        Parameters
        ----------
        *key : key

        Returns
        -------
        docplex.mp.dvar.Var or ``0``

        Raises
        ------
        TypeError
            If the key includes non-scalar(s).
        ValueError
            If the key length is not the same as that of N-dim tuple keys.

        Examples
        --------
        Create DOcplex model:

        >>> from docplex.mp.model import Model
        >>> mdl = Model()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.docplex import add_variables
        >>> arc_flow = add_variables(mdl, arcs, 'C', ub=10, name='arc-flow')

        Lookup with keys:

        >>> arc_flow.lookup('A', 'B')
        docplex.mp.Var(type=C,name='arc-flow_A_B',ub=10)

        >>> arc_flow.lookup('X', 'Y')
        0
        """
        return VarDictNDMixin[tuple[Unpack[Ts]], _dvar.Var].lookup(self, *key)

    def sum(self, *pattern: Hashable) -> LinearExpr | ZeroExpr:
        """Sum all variables, or a subset based on wildcard pattern, in an expression.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        docplex.mp.linear.LinearExpr or docplex.mp.linear.ZeroExpr

        Raises
        ------
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        Create DOcplex model:

        >>> from docplex.mp.model import Model
        >>> mdl = Model()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.docplex import add_variables
        >>> arc_flow = add_variables(mdl, arcs, 'C', ub=10, name='arc-flow')

        Sum all variables:

        >>> arc_flow.sum()
        docplex.mp.LinearExpr(arc-flow_A_B+arc-flow_B_C+arc-flow_C_B)

        Sum subset of variables having ``'B'`` at the second dimension index:

        >>> arc_flow.sum('*', 'B')
        docplex.mp.LinearExpr(arc-flow_A_B+arc-flow_C_B)

        Sum subset of variables having ``'Z'`` at the first dimension index:

        >>> arc_flow.sum('Z', '*')
        docplex.mp.ZeroExpr()
        """
        if pattern:
            res_sub: LinearExpr | ZeroExpr = self.model.sum_vars_all_different(
                self._get_matched_values(*pattern)
            )
            return res_sub

        res: LinearExpr | ZeroExpr = self.model.sum_vars_all_different(self.values())
        return res

    def sum_squares(self, *pattern: Hashable) -> QuadExpr | ZeroExpr:
        """Sum squares of all variables, or a subset based on wildcard pattern, in an expression.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        docplex.mp.quad.QuadExpr or docplex.mp.linear.ZeroExpr

        Raises
        ------
        TypeError
            If the pattern includes non-scalar(s).
        ValueError
            If the pattern is not the same as the length of N-dim tuple keys.
        ValueError
            If the pattern has no wildcard or all wildcards.

        Examples
        --------
        Create DOcplex model:

        >>> from docplex.mp.model import Model
        >>> mdl = Model()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.docplex import add_variables
        >>> arc_flow = add_variables(mdl, arcs, 'C', ub=10, name='arc-flow')

        Sum squares of all variables:

        >>> arc_flow.sum_squares()
        docplex.mp.quad.QuadExpr(arc-flow_A_B^2+arc-flow_B_C^2+arc-flow_C_B^2)

        Sum squares of subset of variables having ``'B'`` at the second dimension index:

        >>> arc_flow.sum_squares('*', 'B')
        docplex.mp.quad.QuadExpr(arc-flow_A_B^2+arc-flow_C_B^2)

        Sum squares of subset of variables having ``'Z'`` at the first dimension index:

        >>> arc_flow.sum_squares('Z', '*')
        docplex.mp.ZeroExpr()
        """
        if pattern:
            res_sub: QuadExpr | ZeroExpr = self.model.sumsq(self._get_matched_values(*pattern))
            return res_sub

        res: QuadExpr = self.model.sumsq(self.values())
        return res

    def dot(self, paramdict: ParamDictND[Any, ParamT]) -> LinearExpr | ZeroExpr:
        """Sum the products of variables with corresponding coef from ParamDictND, in an expression.

        Skips keys not found in the ParamDictND (effectively treating missing coefs as zero).

        Equivalent to::

          model.sum(paramdict[k] * v for k, v in vardict.items() if k in paramdict)

        Parameters
        ----------
        paramdict : ParamDictND
            ParamDictND to be used for dot product; should have tuple keys of same length as
            VarDictND.

        Returns
        -------
        docplex.mp.linear.LinearExpr or docplex.mp.linear.ZeroExpr

        Raises
        ------
        TypeError
            If the paramdict is not an instance of ParamDictND.
        ValueError
            If the paramdict does not have tuple keys of same length as VarDictND.

        Notes
        -----
        This method is equivalent to using the matrix multiplication operator ``@``.

        Both ``ParamDictND @ VarDictND`` and ``VarDictND @ ParamDictND`` will also produce the same
        result.

        Examples
        --------
        Create DOcplex model:

        >>> from docplex.mp.model import Model
        >>> mdl = Model()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.docplex import add_variables
        >>> arc_flow = add_variables(mdl, arcs, 'C', ub=10, name='arc-flow')

        Define parameter:

        >>> from opti_extensions import ParamDictND
        >>> cost = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20})

        Compute dot product (three alternative ways):

        >>> arc_flow.dot(cost)
        docplex.mp.LinearExpr(10arc-flow_A_B+20arc-flow_B_C)

        >>> cost @ arc_flow
        docplex.mp.LinearExpr(10arc-flow_A_B+20arc-flow_B_C)

        >>> arc_flow @ cost
        docplex.mp.LinearExpr(10arc-flow_A_B+20arc-flow_B_C)
        """
        _validate_for_dot_Nd(self._tuplelen, paramdict)
        res: LinearExpr | ZeroExpr = self.model.sum(
            c * v for c, v in _iter_dot_pairs(self._data, paramdict._data)
        )
        return res

    def __matmul__(self, paramdict: ParamDictND[Any, ParamT]) -> LinearExpr | ZeroExpr:
        if not isinstance(paramdict, ParamDictND):
            return NotImplemented
        return self.dot(paramdict)

    def __rmatmul__(self, paramdict: ParamDictND[Any, ParamT]) -> LinearExpr | ZeroExpr:
        if not isinstance(paramdict, ParamDictND):
            return NotImplemented
        return self.dot(paramdict)
