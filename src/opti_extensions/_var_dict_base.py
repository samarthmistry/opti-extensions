# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Base class and shared helpers for VarDict data structures."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Hashable, Iterator, Mapping
from typing import Any

from ._dict_mixins import DictBaseMixin, DictNDMixin
from ._helpers import _build_value_groups, _parse_wildcard_pattern
from ._index_sets import IndexSetBase
from ._param_dicts import ParamDict1D, ParamDictND
from ._typing import Elem1DU, ElemNDT, ElemNDU, ElemT, ParamT, VarT

__all__ = [
    'VarDictBase',
    'VarDictNDMixin',
    '_iter_dot_pairs',
    '_validate_for_dot_1d',
    '_validate_for_dot_Nd',
]


def _validate_for_dot_1d(paramdict: ParamDict1D[Elem1DU, ParamT]) -> None:
    """Validate ParamDict for dot product with VarDict1D.

    Parameters
    ----------
    paramdict : ParamDict1D
        ParamDict1D to be used for dot product.

    Raises
    ------
    TypeError
        If the paramdict is not an instance of ParamDict1D.
    """
    if not isinstance(paramdict, ParamDict1D):
        raise TypeError('Dot product only allowed with ParamDict1D')


def _validate_for_dot_Nd(tuplelen: int | None, paramdict: ParamDictND[ElemNDU, ParamT]) -> None:
    """Validate ParamDict for dot product with VarDictND.

    Parameters
    ----------
    tuplelen : int or None
        Tuple key length of VarDictND.
    paramdict : ParamDictND
        ParamDictND to be used for dot product.

    Raises
    ------
    TypeError
        If the paramdict is not an instance of ParamDictND.
    ValueError
        If the paramdict does not have tuple keys of same length as VarDictND.
    """
    if not isinstance(paramdict, ParamDictND):
        raise TypeError(
            'Dot product only allowed with ParamDictND (having tuple keys of same length as '
            'VarDictND)'
        )
    if paramdict._tuplelen is not None and paramdict._tuplelen != tuplelen:
        raise ValueError('ParamDictND should have tuple keys of same length as VarDictND')


def _iter_dot_pairs(
    var_data: dict[ElemT, VarT], param_data: dict[Any, ParamT]
) -> Iterator[tuple[ParamT, VarT]]:
    """Yield matching ``(coef, var)`` pairs iterating over the smaller mapping.

    Missing keys are skipped since their implicit zero coefficient contributes nothing to the dot
    product.

    Parameters
    ----------
    var_data : dict
        Mapping of variable keys to variable objects.
    param_data : dict
        Mapping of parameter keys to numeric coefficients.

    Yields
    ------
    tuple of (int or float, Var)
        Matching coefficient-variable pairs.
    """
    if len(param_data) <= len(var_data):
        for k, c in param_data.items():
            v = var_data.get(k)
            if v is not None:
                yield c, v
    else:
        for k, v in var_data.items():
            coef = param_data.get(k)
            if coef is not None:
                yield coef, v


class VarDictBase(DictBaseMixin[ElemT, VarT]):
    """Base class for custom mappings to define optimization model variables.

    Disables all mutable mapping operations.

    Parameters
    ----------
    var_dict : Mapping
        Dictionary of variable objects associated with the optimization model.
    indexset : IndexSetBase
        Keys of dictionary encapsulated in an IndexSet.

    Raises
    ------
    ValueError
        If the elements of `indexset` and the keys of `var_dict` are not the same.
    """

    # Private attributes
    # ------------------
    # _data : dict
    #     Underlying dictionary of variable objects.

    __slots__ = ('_data',)

    def __init__(self, var_dict: Mapping[ElemT, VarT], indexset: IndexSetBase[ElemT]) -> None:
        data = dict(var_dict)
        if indexset._set != data.keys():
            raise ValueError(
                f'{indexset.__class__.__name__} elements and {self.__class__.__name__} keys are not'
                ' the same.'
            )

        self._data: dict[ElemT, VarT] = data
        """Underlying dictionary of variable objects."""


class VarDictNDMixin(DictNDMixin[ElemNDT, VarT]):
    """Mixin for N-dim variable mappings providing a direct cached value-group lookup."""

    __slots__ = ()

    _value_groups: dict[tuple[int, ...], defaultdict[tuple[Hashable, ...], list[VarT]]]

    def _groupby_values(self, *indices: int) -> defaultdict[tuple[Hashable, ...], list[VarT]]:
        """Group variables by key values at `indices`, caching results in `_value_groups`.

        Parameters
        ----------
        *indices : int
            Dimension indices to group on.

        Returns
        -------
        defaultdict of tuple to list
        """
        if indices in self._value_groups:
            return self._value_groups[indices]

        group = _build_value_groups(self._data.items(), indices)
        self._value_groups[indices] = group
        return group

    def _get_matched_values(self, *pattern: Any) -> list[VarT]:
        """Return cached list of variables matching `pattern` without copying.

        Parameters
        ----------
        *pattern : Any
            Wildcard pattern with one entry per dimension.

        Returns
        -------
        list
            Matching variable objects (empty list if no match).
        """
        tuplelen = self._tuplelen or len(next(iter(self._data)))
        indices, given = _parse_wildcard_pattern(pattern, tuplelen, noun='key')
        matched = self._groupby_values(*indices).get(given)
        return matched if matched is not None else []

    def _subset_values(self, *pattern: Any) -> list[VarT]:
        """Return a shallow copy of variables matching the wildcard pattern.

        Parameters
        ----------
        *pattern : Any
            Wildcard pattern with one entry per dimension.

        Returns
        -------
        list
            Variable objects matching the pattern.
        """
        return self._get_matched_values(*pattern).copy()
