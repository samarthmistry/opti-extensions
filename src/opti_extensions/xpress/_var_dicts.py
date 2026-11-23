# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""VarDict data structures."""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from typing import Any, Literal, final

import xpress as xp
from typing_extensions import Never, Unpack, deprecated

from .._dict_mixins import Dict1DMixin, DictNDMixin, IndexSetT
from .._index_sets import IndexSet1D, IndexSetND
from .._param_dicts import ParamDict1D, ParamDictND
from .._typing import (
    Elem1DT,
    ElemNDT,
    ElemT,
    ParamT,
    Ts,
)
from .._var_dict_base import VarDictBase, _validate_for_dot_1d, _validate_for_dot_Nd


class VarDictCore(VarDictBase[ElemT, xp.var, IndexSetT]):
    """Base class for custom mappings to define xpress problem variables.

    Provides runtime type checks to ensure variables are `xpress.var` objects.

    Parameters
    ----------
    xp_var_dict : dict or VarDict
        Mapping of variable objects associated with the xpress problem.
    indexset : IndexSetBase
        Keys of mapping encapsulated in an IndexSet.
    problem : xpress.problem
        Xpress problem associated with the variable objects.
    vartype : int
        Variable type for new variable (`xpress.continuous`, `xpress.binary`, `xpress.integer`,
        `xpress.semicontinuous`, `xpress.semiinteger`, or `xpress.partiallyinteger`).

    Raises
    ------
    TypeError
        If `xp_var_dict` is not a dict or VarDict, or if any value is not an `xpress.var` object.
    ValueError
        If `xp_var_dict` is empty, or if the elements of `indexset` and the keys of `xp_var_dict`
        are not the same.
    """

    __slots__ = ('_problem', '_vartype')

    def __init__(
        self,
        xp_var_dict: Mapping[ElemT, xp.var],
        /,
        *,
        indexset: IndexSetT,
        problem: xp.problem,
        vartype: int,
    ) -> None:
        self._validate_xp_var_dict(xp_var_dict)

        self._problem = problem
        self._vartype = vartype

        super().__init__(xp_var_dict, indexset)

    @property
    def problem(self) -> xp.problem:
        """The Xpress problem associated with the variables.

        Returns
        -------
        xpress.problem
        """
        return self._problem

    @property
    def vartype(self) -> int:
        """The variable type corresponding to the xpress variables.

        Returns
        -------
        int
        """
        return self._vartype

    @staticmethod
    def _validate_xp_var_dict(xp_var_dict: Mapping[ElemT, xp.var]) -> None:
        """Validate that the input is a populated dict or VarDict of xpress variables.

        Parameters
        ----------
        xp_var_dict : dict or VarDict
            Input mapping for VarDict.

        Raises
        ------
        TypeError
            If the input is not a dict or VarDict, or if any value is not an xpress variable.
        ValueError
            If the input is empty.
        """
        if not isinstance(xp_var_dict, (dict, VarDictBase)):
            raise TypeError('input should be a dict')
        if not xp_var_dict:
            raise ValueError('dict should be populated')
        if any(not isinstance(x, xp.var) for x in xp_var_dict.values()):
            raise TypeError('dict values should be xpress.var objects')


@final
class VarDict1D(
    VarDictCore[Elem1DT, IndexSet1D[Elem1DT]], Dict1DMixin[Elem1DT, xp.var]
):  # numpydoc ignore=PR02
    """Custom mappings to define xpress problem variables with 1-dim scalar keys.

    Parameters
    ----------
    xp_var_dict : dict or VarDict
        Mapping of variable objects from xpress.
    indexset : IndexSet1D
        Keys of mapping encapsulated in IndexSet1D.
    problem : xpress.problem
        Xpress problem associated with the variable objects.
    vartype : int
        Variable type for new variable (`xpress.continuous`, `xpress.binary`, `xpress.integer`,
        `xpress.semicontinuous`, `xpress.semiinteger`, or `xpress.partiallyinteger`).
    value_name : str, optional
        Name to refer to variables - not used internally, and solely for user reference.
    """

    # Private attributes
    # ------------------
    # _indexset : IndexSet1D
    #     Index-set of keys.

    __slots__ = ('_key_name', '_value_name')

    @deprecated(
        'This class is not meant to be instantiated; VarDict1D is built through the '
        'opti_extensions.xpress.addVariables function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDict1D[Elem1DT]:
        raise TypeError(
            'This class is not meant to be instantiated; VarDict1D is built through the '
            'opti_extensions.xpress.addVariables function'
        )

    @classmethod
    def _create(
        cls,
        xp_var_dict: Mapping[Elem1DT, xp.var],
        indexset: IndexSet1D[Elem1DT],
        /,
        *,
        problem: xp.problem,
        vartype: int,
        value_name: str | None = None,
    ) -> VarDict1D[Elem1DT]:
        # Private method to construct VarDict1D
        instance = object.__new__(cls)
        instance.key_name = indexset.name
        instance.value_name = value_name
        VarDictCore[Elem1DT, IndexSet1D[Elem1DT]].__init__(
            instance, xp_var_dict, indexset=indexset, problem=problem, vartype=vartype
        )
        return instance

    def lookup(self, key: Elem1DT) -> xp.var | Literal[0]:
        """Get the variable for the specified key, or zero if it is not found.

        Parameters
        ----------
        key : key

        Returns
        -------
        xpress.var or ``0``

        Examples
        --------
        Create xpress problem:

        >>> import xpress as xp
        >>> import warnings
        >>> warnings.filterwarnings('ignore', category=xp.LicenseWarning)

        >>> prob = xp.problem()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.xpress import addVariables
        >>> node_select = addVariables(prob, nodes, name='node-select', vartype=xp.binary)

        Lookup for keys:

        >>> node_select.lookup('A')
        node-select(A)

        >>> node_select.lookup('Z')
        0
        """
        return super().lookup(key)

    def sum(self) -> xp.expression:
        """Sum all variables in an expression.

        Returns
        -------
        xpress.expression

        Examples
        --------
        Create xpress problem:

        >>> import xpress as xp
        >>> import warnings
        >>> warnings.filterwarnings('ignore', category=xp.LicenseWarning)

        >>> prob = xp.problem()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.xpress import addVariables
        >>> node_select = addVariables(prob, nodes, name='node-select', vartype=xp.binary)

        Sum all variables:

        >>> node_select.sum()
        node-select(A) + node-select(B) + node-select(C)
        """
        return xp.Sum(list(self.values()))

    def sum_squares(self) -> xp.expression:
        """Sum squares of all variables in an expression.

        Returns
        -------
        xpress.expression

        Examples
        --------
        Create xpress problem:

        >>> import xpress as xp
        >>> import warnings
        >>> warnings.filterwarnings('ignore', category=xp.LicenseWarning)

        >>> prob = xp.problem()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.xpress import addVariables
        >>> node_select = addVariables(prob, nodes, name='node-select', vartype=xp.binary)

        Sum squares of all variables:

        >>> node_select.sum_squares()
        node-select(A) ** 2 + node-select(B) ** 2 + node-select(C) ** 2
        """
        return xp.Sum(v**2 for v in self.values())

    def dot(self, paramdict: ParamDict1D[Any, ParamT]) -> xp.expression:
        """Sum the products of variables with corresponding coef from ParamDict1D, in an expression.

        Assumes the coef to be zero if not found in the ParamDict1D.

        Equivalent to::

          xp.Sum(paramdict.get(k, 0) * v for k, v in vardict.items())

        Parameters
        ----------
        paramdict : ParamDict1D
            ParamDict1D to be used for dot product.

        Returns
        -------
        xpress.expression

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
        Create xpress problem:

        >>> import xpress as xp
        >>> import warnings
        >>> warnings.filterwarnings('ignore', category=xp.LicenseWarning)

        >>> prob = xp.problem()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.xpress import addVariables
        >>> node_select = addVariables(prob, nodes, name='node-select', vartype=xp.binary)

        Define parameter:

        >>> from opti_extensions import ParamDict1D
        >>> fixed_cost = ParamDict1D({'A': 100, 'B': 200})

        Compute dot product (three alternative ways):

        >>> node_select.dot(fixed_cost)
        100 * node-select(A) + 200 * node-select(B)

        >>> fixed_cost @ node_select
        100 * node-select(A) + 200 * node-select(B)

        >>> node_select @ fixed_cost
        100 * node-select(A) + 200 * node-select(B)
        """
        _validate_for_dot_1d(paramdict)
        return xp.Sum(paramdict.get(k, 0) * v for k, v in self.items())

    __matmul__ = dot

    __rmatmul__ = dot


@final
class VarDictND(
    VarDictCore[ElemNDT, IndexSetND[ElemNDT]], DictNDMixin[ElemNDT, xp.var]
):  # numpydoc ignore=PR02
    """Custom mappings to define xpress problem variables with N-dim tuple keys.

    Parameters
    ----------
    xp_var_dict : dict or VarDict
        Mapping of variable objects from xpress.
    indexset : IndexSetND
        Keys of dictionary encapsulated in IndexSetND.
    problem : xpress.problem
        Xpress problem associated with the variable objects.
    vartype : int
        Variable type for new variable (`xpress.continuous`, `xpress.binary`, `xpress.integer`,
        `xpress.semicontinuous`, `xpress.semiinteger`, or `xpress.partiallyinteger`).
    value_name : str, optional
        Name to refer to variables - not used internally, and solely for user reference.
    """

    # Private attributes
    # ------------------
    # _indexset : IndexSetND
    #     Index-set of keys.

    __slots__ = ('_key_names', '_value_name')

    @deprecated(
        'This class is not meant to be instantiated; VarDictND is built through the '
        'opti_extensions.xpress.addVariables function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDictND[ElemNDT]:
        raise TypeError(
            'This class is not meant to be instantiated; VarDictND is built through the '
            'opti_extensions.xpress.addVariables function'
        )

    @classmethod
    def _create(
        cls,
        xp_var_dict: Mapping[ElemNDT, xp.var],
        indexset: IndexSetND[ElemNDT],
        /,
        *,
        problem: xp.problem,
        vartype: int,
        value_name: str | None = None,
    ) -> VarDictND[ElemNDT]:
        # Private method to construct VarDictND
        instance = object.__new__(cls)
        instance.key_names = indexset.names
        instance.value_name = value_name
        VarDictCore[ElemNDT, IndexSetND[ElemNDT]].__init__(
            instance, xp_var_dict, indexset=indexset, problem=problem, vartype=vartype
        )
        return instance

    def lookup(self: VarDictND[tuple[Unpack[Ts]]], *key: Unpack[Ts]) -> xp.var | Literal[0]:
        """Get the variable for the specified key, or zero if it is not found.

        Parameters
        ----------
        *key : key

        Returns
        -------
        xpress.var or ``0``

        Raises
        ------
        TypeError
            If the key includes non-scalar(s).
        ValueError
            If the key length is not the same as that of N-dim tuple keys.

        Examples
        --------
        Create xpress problem:

        >>> import xpress as xp
        >>> import warnings
        >>> warnings.filterwarnings('ignore', category=xp.LicenseWarning)

        >>> prob = xp.problem()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.xpress import addVariables
        >>> arc_flow = addVariables(prob, arcs, name='arc-flow', ub=10, vartype=xp.continuous)

        Lookup with keys:

        >>> arc_flow.lookup('A', 'B')
        arc-flow(('A', 'B'))

        >>> arc_flow.lookup('X', 'Y')
        0
        """
        return DictNDMixin[tuple[Unpack[Ts]], xp.var].lookup(self, *key)

    def sum(self, *pattern: Hashable) -> xp.expression:
        """Sum all variables, or a subset based on wildcard pattern, in an expression.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        xpress.expression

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
        Create xpress problem:

        >>> import xpress as xp
        >>> import warnings
        >>> warnings.filterwarnings('ignore', category=xp.LicenseWarning)

        >>> prob = xp.problem()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.xpress import addVariables
        >>> arc_flow = addVariables(prob, arcs, name='arc-flow', ub=10, vartype=xp.continuous)

        Sum all variables:

        >>> arc_flow.sum()
        arc-flow(('A', 'B')) + arc-flow(('B', 'C')) + arc-flow(('C', 'B'))

        Sum subset of variables having ``'B'`` at the second dimension index:

        >>> arc_flow.sum('*', 'B')
        arc-flow(('A', 'B')) + arc-flow(('C', 'B'))

        Sum subset of variables having ``'Z'`` at the first dimension index:

        >>> arc_flow.sum('Z', '*')
        0
        """
        if pattern:
            return xp.Sum(self._subset_values(*pattern))
        return xp.Sum(list(self.values()))

    def sum_squares(self, *pattern: Hashable) -> xp.expression:
        """Sum squares of all variables, or a subset based on wildcard pattern, in an expression.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        xpress.expression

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
        Create xpress problem:

        >>> import xpress as xp
        >>> import warnings
        >>> warnings.filterwarnings('ignore', category=xp.LicenseWarning)

        >>> prob = xp.problem()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.xpress import addVariables
        >>> arc_flow = addVariables(prob, arcs, name='arc-flow', ub=10, vartype=xp.continuous)

        Sum squares of all variables:

        >>> arc_flow.sum_squares()
        arc-flow(('A', 'B')) ** 2 + arc-flow(('B', 'C')) ** 2 + arc-flow(('C', 'B')) ** 2

        Sum squares of subset of variables having ``'B'`` at the second dimension index:

        >>> arc_flow.sum_squares('*', 'B')
        arc-flow(('A', 'B')) ** 2 + arc-flow(('C', 'B')) ** 2

        Sum squares of subset of variables having ``'Z'`` at the first dimension index:

        >>> arc_flow.sum_squares('Z', '*')
        0
        """
        if pattern:
            return xp.Sum(v**2 for v in self._subset_values(*pattern))
        return xp.Sum(v**2 for v in self.values())

    def dot(self, paramdict: ParamDictND[Any, ParamT]) -> xp.expression:
        """Sum the products of variables with corresponding coef from ParamDictND, in an expression.

        Assumes the coef to be zero if not found in the ParamDictND.

        Equivalent to::

          xp.Sum(paramdict.get(k, 0) * v for k, v in vardict.items())

        Parameters
        ----------
        paramdict : ParamDictND
            ParamDictND to be used for dot product; should have tuple keys of same length as
            VarDictND.

        Returns
        -------
        xpress.expression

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
        Create xpress problem:

        >>> import xpress as xp
        >>> import warnings
        >>> warnings.filterwarnings('ignore', category=xp.LicenseWarning)

        >>> prob = xp.problem()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.xpress import addVariables
        >>> arc_flow = addVariables(prob, arcs, name='arc-flow', ub=10, vartype=xp.continuous)

        Define parameter:

        >>> from opti_extensions import ParamDictND
        >>> cost = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20})

        Compute dot product (three alternative ways):

        >>> arc_flow.dot(cost)
        10 * arc-flow(('A', 'B')) + 20 * arc-flow(('B', 'C'))

        >>> cost @ arc_flow
        10 * arc-flow(('A', 'B')) + 20 * arc-flow(('B', 'C'))

        >>> arc_flow @ cost
        10 * arc-flow(('A', 'B')) + 20 * arc-flow(('B', 'C'))
        """
        _validate_for_dot_Nd(self._indexset, paramdict)
        return xp.Sum(paramdict.get(k, 0) * v for k, v in self.items())

    __matmul__ = dot

    __rmatmul__ = dot
