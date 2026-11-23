# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""VarDict data structures."""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from typing import Any, Literal, NoReturn, final

import highspy.highs as _highs
from highspy import Highs as HighsModel  # pyright: ignore[reportAttributeAccessIssue]
from highspy import HighsVarType
from highspy.highs import highs_linear_expression, highs_var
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


class VarDictCore(VarDictBase[ElemT, _highs.highs_var, IndexSetT]):
    """Base class for custom mappings to define highspy model variables.

    Provides runtime type checks to ensure variables are `highspy.highs_var` objects.

    Parameters
    ----------
    highs_var_dict : dict or VarDict
        Mapping of variable objects associated with the highspy model.
    indexset : IndexSetBase
        Keys of mapping encapsulated in an IndexSet.
    model : highspy.Highs
        The highspy model associated with the variable objects.
    type : highspy.HighsVarType
        Variable type for new variable (`HighsVarType.kContinuous`, `HighsVarType.kInteger`,
        `HighsVarType.kSemiContinuous`, or `HighsVarType.kSemiInteger`).

    Raises
    ------
    TypeError
        If `highs_var_dict` is not a dict or VarDict, or if any value is not a `highspy.highs_var`
        object.
    ValueError
        If `highs_var_dict` is empty, or if the elements of `indexset` and the keys of
        `highs_var_dict` are not the same.
    """

    __slots__ = ('_Highs', '_type')

    def __init__(
        self,
        highs_var_dict: Mapping[ElemT, highs_var],
        /,
        *,
        indexset: IndexSetT,
        model: HighsModel,
        type: HighsVarType,
    ) -> None:
        self._validate_highs_var_dict(highs_var_dict)

        self._Highs = model
        self._type = type

        super().__init__(highs_var_dict, indexset)

    @property
    def Highs(self) -> HighsModel:
        """The highspy model associated with the variables.

        Returns
        -------
        highspy.Highs
        """
        return self._Highs

    @property
    def type(self) -> HighsVarType:
        """The variable type corresponding to the highspy variables.

        Returns
        -------
        highspy.HighsVarType
        """
        return self._type

    @staticmethod
    def _validate_highs_var_dict(highs_var_dict: Mapping[ElemT, highs_var]) -> None:
        """Validate that the input is a populated dict or VarDict of highspy variables.

        Parameters
        ----------
        highs_var_dict : dict or VarDict
            Input mapping for VarDict.

        Raises
        ------
        TypeError
            If the input is not a dict or VarDict, or its values are not highspy.highs_var objects.
        ValueError
            If the input is empty.
        """
        if not isinstance(highs_var_dict, (dict, VarDictBase)):
            raise TypeError('input should be a dict')
        if not highs_var_dict:
            raise ValueError('dict should be populated')
        if any(not isinstance(x, highs_var) for x in highs_var_dict.values()):
            raise TypeError('dict values should be highspy.highs_var objects')


@final
class VarDict1D(
    VarDictCore[Elem1DT, IndexSet1D[Elem1DT]], Dict1DMixin[Elem1DT, _highs.highs_var]
):  # numpydoc ignore=PR02
    """Custom mappings to define highspy model variables with 1-dim scalar keys.

    Parameters
    ----------
    highs_var_dict : dict or VarDict
        Mapping of variable objects from highspy.
    indexset : IndexSet1D
        Keys of mapping encapsulated in IndexSet1D.
    model : highspy.Highs
        The highspy model associated with the variable objects.
    type : highspy.HighsVarType
        Variable type for new variable (`HighsVarType.kContinuous`, `HighsVarType.kInteger`,
        `HighsVarType.kSemiContinuous`, or `HighsVarType.kSemiInteger`).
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
        'opti_extensions.highspy.addVariables function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDict1D[Elem1DT]:
        raise TypeError(
            'This class is not meant to be instantiated; VarDict1D is built through the '
            'opti_extensions.highspy.addVariables function'
        )

    @classmethod
    def _create(
        cls,
        highs_var_dict: Mapping[Elem1DT, highs_var],
        indexset: IndexSet1D[Elem1DT],
        /,
        *,
        model: HighsModel,
        type: HighsVarType,
        value_name: str | None = None,
    ) -> VarDict1D[Elem1DT]:
        # Private method to construct VarDict1D
        instance = object.__new__(cls)
        instance.key_name = indexset.name
        instance.value_name = value_name
        VarDictCore[Elem1DT, IndexSet1D[Elem1DT]].__init__(
            instance, highs_var_dict, indexset=indexset, model=model, type=type
        )
        return instance

    def lookup(self, key: Elem1DT) -> highs_var | Literal[0]:
        """Get the variable for the specified key, or zero if it is not found.

        Parameters
        ----------
        key : key

        Returns
        -------
        highspy.highs_var or ``0``

        Examples
        --------
        Create highspy model:

        >>> from highspy import Highs, HighsVarType
        >>> mdl = Highs()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.highspy import addVariables
        >>> node_select = addVariables(
        ...     mdl, nodes, type=HighsVarType.kInteger, lb=0, ub=1, name_prefix='node-select_'
        ... )

        Lookup for keys:

        >>> node_select.lookup('A')
        highs_var(0)

        >>> node_select.lookup('Z')
        0
        """
        return super().lookup(key)

    def sum(self) -> highs_linear_expression:
        """Sum all variables in an expression.

        Returns
        -------
        highspy.highs_linear_expression

        Examples
        --------
        Create highspy model:

        >>> from highspy import Highs, HighsVarType
        >>> mdl = Highs()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.highspy import addVariables
        >>> node_select = addVariables(
        ...     mdl, nodes, type=HighsVarType.kInteger, lb=0, ub=1, name_prefix='node-select_'
        ... )

        Sum all variables:

        >>> node_select.sum()
        1.0_v0  1.0_v1  1.0_v2
        """
        return self.Highs.qsum(self.values())

    @deprecated('`sum_squares` is not implemented for highspy.', category=None)
    def sum_squares(self, *args: Any, **kwargs: Any) -> NoReturn:  # numpydoc ignore=PR01
        """Sum squares of variables in an expression.

        Raises
        ------
        NotImplementedError
            This method is not implemented for highspy as it does not support quadratic expressions.
        """
        raise NotImplementedError(
            'sum_squares is not implemented for highspy as it does not support '
            'quadratic expressions'
        )

    def dot(self, paramdict: ParamDict1D[Any, ParamT]) -> highs_linear_expression:
        """Sum the products of variables with corresponding coef from ParamDict1D, in an expression.

        Assumes the coef to be zero if not found in the ParamDict1D.

        Equivalent to::

          highspy.Highs.qsum(paramdict.get(k, 0) * v for k, v in vardict.items())

        Parameters
        ----------
        paramdict : ParamDict1D
            ParamDict1D to be used for dot product.

        Returns
        -------
        highspy.highs_linear_expression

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
        Create highspy model:

        >>> from highspy import Highs, HighsVarType
        >>> mdl = Highs()

        Create index-set:

        >>> nodes = IndexSet1D(['A', 'B', 'C'], name='node')

        Add variables:

        >>> from opti_extensions.highspy import addVariables
        >>> node_select = addVariables(
        ...     mdl, nodes, type=HighsVarType.kInteger, lb=0, ub=1, name_prefix='node-select_'
        ... )

        Define parameter:

        >>> from opti_extensions import ParamDict1D
        >>> fixed_cost = ParamDict1D({'A': 100, 'B': 200})

        Compute dot product (three alternative ways):

        >>> node_select.dot(fixed_cost)
        100.0_v0  200.0_v1  0.0_v2

        >>> fixed_cost @ node_select
        100.0_v0  200.0_v1  0.0_v2

        >>> node_select @ fixed_cost
        100.0_v0  200.0_v1  0.0_v2
        """
        _validate_for_dot_1d(paramdict)
        return self.Highs.qsum(paramdict.get(k, 0) * v for k, v in self.items())

    __matmul__ = dot

    __rmatmul__ = dot


@final
class VarDictND(
    VarDictCore[ElemNDT, IndexSetND[ElemNDT]], DictNDMixin[ElemNDT, _highs.highs_var]
):  # numpydoc ignore=PR02
    """Custom mappings to define highspy model variables with N-dim tuple keys.

    Parameters
    ----------
    highs_var_dict : dict or VarDict
        Mapping of variable objects from highspy.
    indexset : IndexSetND
        Keys of dictionary encapsulated in IndexSetND.
    model : highspy.Highs
        The highspy model associated with the variable objects.
    type : highspy.HighsVarType
        Variable type for new variable (`HighsVarType.kContinuous`, `HighsVarType.kInteger`,
        `HighsVarType.kSemiContinuous`, or `HighsVarType.kSemiInteger`).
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
        'opti_extensions.highspy.addVariables function',
        category=None,
    )
    def __new__(cls, _disallow: Never, /, *args: Never, **kwargs: Never) -> VarDictND[ElemNDT]:
        raise TypeError(
            'This class is not meant to be instantiated; VarDictND is built through the '
            'opti_extensions.highspy.addVariables function'
        )

    @classmethod
    def _create(
        cls,
        highs_var_dict: Mapping[ElemNDT, highs_var],
        indexset: IndexSetND[ElemNDT],
        /,
        *,
        model: HighsModel,
        type: HighsVarType,
        value_name: str | None = None,
    ) -> VarDictND[ElemNDT]:
        # Private method to construct VarDictND
        instance = object.__new__(cls)
        instance.key_names = indexset.names
        instance.value_name = value_name
        VarDictCore[ElemNDT, IndexSetND[ElemNDT]].__init__(
            instance, highs_var_dict, indexset=indexset, model=model, type=type
        )
        return instance

    def lookup(self: VarDictND[tuple[Unpack[Ts]]], *key: Unpack[Ts]) -> highs_var | Literal[0]:
        """Get the variable for the specified key, or zero if it is not found.

        Parameters
        ----------
        *key : key

        Returns
        -------
        highspy.highs_var or ``0``

        Raises
        ------
        TypeError
            If the key includes non-scalar(s).
        ValueError
            If the key length is not the same as that of N-dim tuple keys.

        Examples
        --------
        Create highspy model:

        >>> from highspy import Highs, HighsVarType
        >>> mdl = Highs()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.highspy import addVariables
        >>> arc_flow = addVariables(
        ...     mdl, arcs, ub=10, type=HighsVarType.kContinuous, name_prefix='arc-flow_'
        ... )

        Lookup with keys:

        >>> arc_flow.lookup('A', 'B')
        highs_var(0)

        >>> arc_flow.lookup('X', 'Y')
        0
        """
        return DictNDMixin[tuple[Unpack[Ts]], _highs.highs_var].lookup(self, *key)

    def sum(self, *pattern: Hashable) -> highs_linear_expression:
        """Sum all variables, or a subset based on wildcard pattern, in an expression.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Returns
        -------
        highspy.highs_linear_expression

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
        Create highspy model:

        >>> from highspy import Highs, HighsVarType
        >>> mdl = Highs()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.highspy import addVariables
        >>> arc_flow = addVariables(
        ...     mdl, arcs, ub=10, type=HighsVarType.kContinuous, name_prefix='arc-flow_'
        ... )

        Sum all variables:

        >>> arc_flow.sum()
        1.0_v0  1.0_v1  1.0_v2

        Sum subset of variables having ``'B'`` at the second dimension index:

        >>> arc_flow.sum('*', 'B')
        1.0_v0  1.0_v2

        Sum subset of variables having ``'Z'`` at the first dimension index:

        >>> arc_flow.sum('Z', '*')
        <BLANKLINE>
        """
        if pattern:
            return self.Highs.qsum(self._subset_values(*pattern))

        res: highs_linear_expression = self.Highs.qsum(self.values())
        return res

    @deprecated('`sum_squares` is not implemented for highspy.', category=None)
    def sum_squares(  # numpydoc ignore=PR01,PR02
        self, *args: Any, **kwargs: Any
    ) -> NoReturn:
        """Sum squares of variables, or a subset based on wildcard pattern, in an expression.

        Parameters
        ----------
        *pattern : Any, optional
            For subsets, the pattern requires one value for each dimension of the N-dim tuple key.
            The single-character string ``'*'`` (asterisk) can be used as a wildcard to represent
            all possible values for a dimension.

        Raises
        ------
        NotImplementedError
            This method is not implemented for highspy as it does not support quadratic expressions.
        """
        raise NotImplementedError(
            'sum_squares is not implemented for highspy as it does not support '
            'quadratic expressions'
        )

    def dot(self, paramdict: ParamDictND[Any, ParamT]) -> highs_linear_expression:
        """Sum the products of variables with corresponding coef from ParamDictND, in an expression.

        Assumes the coef to be zero if not found in the ParamDictND.

        Equivalent to::

          highspy.Highs.qsum(paramdict.get(k, 0) * v for k, v in vardict.items())

        Parameters
        ----------
        paramdict : ParamDictND
            ParamDictND to be used for dot product; should have tuple keys of same length as
            VarDictND.

        Returns
        -------
        highspy.highs_linear_expression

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
        Create highspy model:

        >>> from highspy import Highs, HighsVarType
        >>> mdl = Highs()

        Create index-set:

        >>> arcs = IndexSetND([('A', 'B'), ('B', 'C'), ('C', 'B')], names=['ori', 'des'])

        Add variables:

        >>> from opti_extensions.highspy import addVariables
        >>> arc_flow = addVariables(
        ...     mdl, arcs, ub=10, type=HighsVarType.kContinuous, name_prefix='arc-flow_'
        ... )

        Define parameter:

        >>> from opti_extensions import ParamDictND
        >>> cost = ParamDictND({('A', 'B'): 10, ('B', 'C'): 20})

        Compute dot product (three alternative ways):

        >>> arc_flow.dot(cost)
        10.0_v0  20.0_v1  0.0_v2

        >>> cost @ arc_flow
        10.0_v0  20.0_v1  0.0_v2

        >>> arc_flow @ cost
        10.0_v0  20.0_v1  0.0_v2
        """
        _validate_for_dot_Nd(self._indexset, paramdict)
        return self.Highs.qsum(paramdict.get(k, 0) * v for k, v in self.items())

    __matmul__ = dot

    __rmatmul__ = dot
