# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Base class for VarDict data structures."""

from __future__ import annotations

import copy
from collections.abc import Mapping

from ._dict_mixins import DictBaseMixin, IndexSetT
from ._index_sets import IndexSetND
from ._param_dicts import ParamDict1D, ParamDictND
from ._typing import Elem1DU, ElemNDT, ElemNDU, ElemT, ParamT, VarT

__all__ = ['VarDictBase', '_validate_for_dot_1d', '_validate_for_dot_Nd']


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


def _validate_for_dot_Nd(
    indexset: IndexSetND[ElemNDT], paramdict: ParamDictND[ElemNDU, ParamT]
) -> None:
    """Validate ParamDict for dot product with VarDictND.

    Parameters
    ----------
    indexset : IndexSetND
        Index-set of keys of VarDictND.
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
    elif paramdict and paramdict._indexset._tuplelen != indexset._tuplelen:
        raise ValueError('ParamDictND should have tuple keys of same length as VarDictND')


class VarDictBase(DictBaseMixin[ElemT, VarT, IndexSetT]):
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
    # _indexset : IndexSetBase
    #     Index-set of keys.

    __slots__ = ('_data', '_indexset')

    def __init__(self, var_dict: Mapping[ElemT, VarT], indexset: IndexSetT) -> None:
        if indexset._set != set(var_dict.keys()):
            raise ValueError(
                f'{indexset.__class__.__name__} elements and {self.__class__.__name__} keys are not'
                ' the same.'
            )

        self._data: dict[ElemT, VarT] = dict(var_dict)
        """Underlying dictionary of variable objects."""
        cloned = copy.copy(indexset)
        cloned._list = indexset._list.copy()
        cloned._set = indexset._set.copy()
        if isinstance(cloned, IndexSetND):
            cloned._index_groups = {}
            if cloned._names is not None:
                cloned._names = cloned._names.copy()
        self._indexset: IndexSetT = cloned
        """Index-set of keys."""
