# Copyright 2025 Samarth Mistry
# This file is part of the `opti-extensions` package, which is released under
# the Apache Licence, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

"""Other methods of ParamDict1D & ParamDictND."""

import pytest

from opti_extensions import ParamDict1D, ParamDictND


@pytest.mark.parametrize(
    '_input, _expected',
    [
        ('paramdict1d_emp', 'paramdict1d_emp'),
        ('paramdict1d_pop3', 'paramdict1d_emp'),
        ('paramdictNd_emp', 'paramdictNd_emp'),
        ('paramdictNd_pop3', 'paramdictNd_emp'),
    ],
)
def test_paramdict_clear_output_pass(request, _input, _expected):
    input = request.getfixturevalue(_input)
    expected = request.getfixturevalue(_expected)
    input.clear()
    assert input == expected


@pytest.mark.parametrize(
    '_input',
    ['paramdict1d_emp', 'paramdict1d_pop3', 'paramdictNd_emp', 'paramdictNd_pop3'],
)
def test_paramdict_copy_pass(request, _input):
    input = request.getfixturevalue(_input)
    copied = input.copy()
    assert type(copied) is type(input)
    assert copied == input
    assert copied is not input


@pytest.mark.parametrize(
    '_input, key, default, expected',
    [
        ('paramdict1d_emp', 'A', None, None),
        ('paramdict1d_emp', 'A', 9, 9),
        ('paramdict1d_pop3', 'A', None, 0),
        ('paramdict1d_pop3', 'A', 9, 0),
        ('paramdict1d_pop3', 'Z', None, None),
        ('paramdict1d_pop3', 'Z', 9, 9),
        ('paramdictNd_emp', ('A', 'B'), None, None),
        ('paramdictNd_emp', ('A', 'B'), 9, 9),
        ('paramdictNd_pop3', ('A', 'B'), None, 0),
        ('paramdictNd_pop3', ('A', 'B'), 9, 0),
        ('paramdictNd_pop3', ('Y', 'Z'), None, None),
        ('paramdictNd_pop3', ('Y', 'Z'), 9, 9),
    ],
)
def test_paramdict_get_pass(request, _input, key, default, expected):
    input = request.getfixturevalue(_input)
    value = input.get(key, default)
    assert value == expected


@pytest.mark.parametrize(
    '_input, key, default, popped, expected',
    [
        ('paramdict1d_pop2', 'A', None, 0, ParamDict1D({'B': 1})),
        ('paramdict1d_pop2', 'A', 9, 0, ParamDict1D({'B': 1})),
        ('paramdict1d_pop2', 'Z', None, None, ParamDict1D({'A': 0, 'B': 1})),
        ('paramdict1d_pop2', 'Z', 9, 9, ParamDict1D({'A': 0, 'B': 1})),
        ('paramdict1d_pop2', 'Z', 9.0, 9.0, ParamDict1D({'A': 0, 'B': 1})),
        ('paramdict1d_pop2', 'Z', '9', '9', ParamDict1D({'A': 0, 'B': 1})),
        ('paramdict1d_pop2', 'Z', (8, 9), (8, 9), ParamDict1D({'A': 0, 'B': 1})),
        ('paramdictNd_pop2', ('A', 'B'), None, 0, ParamDictND({('C', 'D'): 1})),
        ('paramdictNd_pop2', ('A', 'B'), 9, 0, ParamDictND({('C', 'D'): 1})),
        ('paramdictNd_pop2', ('Y', 'Z'), None, None, ParamDictND({('A', 'B'): 0, ('C', 'D'): 1})),
        ('paramdictNd_pop2', ('Y', 'Z'), 9, 9, ParamDictND({('A', 'B'): 0, ('C', 'D'): 1})),
        ('paramdictNd_pop2', ('Y', 'Z'), 9.0, 9.0, ParamDictND({('A', 'B'): 0, ('C', 'D'): 1})),
        ('paramdictNd_pop2', ('Y', 'Z'), '9', '9', ParamDictND({('A', 'B'): 0, ('C', 'D'): 1})),
        (
            'paramdictNd_pop2',
            ('Y', 'Z'),
            (8, 9),
            (8, 9),
            ParamDictND({('A', 'B'): 0, ('C', 'D'): 1}),
        ),
    ],
)
def test_paramdict_pop_wdefault_pass(request, _input, key, default, popped, expected):
    input = request.getfixturevalue(_input)
    value = input.pop(key, default)
    assert value == popped
    assert input == expected


@pytest.mark.parametrize(
    '_input, key, popped, expected',
    [
        ('paramdict1d_pop2', 'A', 0, ParamDict1D({'B': 1})),
        ('paramdict1d_pop2', 'A', 0, ParamDict1D({'B': 1})),
        ('paramdictNd_pop2', ('A', 'B'), 0, ParamDictND({('C', 'D'): 1})),
        ('paramdictNd_pop2', ('A', 'B'), 0, ParamDictND({('C', 'D'): 1})),
    ],
)
def test_paramdict_pop_wodefault_pass(request, _input, key, popped, expected):
    input = request.getfixturevalue(_input)
    value = input.pop(key)
    assert value == popped
    assert input == expected


@pytest.mark.parametrize(
    '_input, key',
    [('paramdict1d_pop2', 'Z'), ('paramdictNd_pop2', ('Y', 'Z'))],
)
def test_paramdict_pop_wodefault_keyerr(request, _input, key):
    input = request.getfixturevalue(_input)
    with pytest.raises(KeyError):
        input.pop(key)


@pytest.mark.parametrize(
    '_input, popped1, expected1, popped2, expected2',
    [
        ('paramdict1d_pop2', ('B', 1), ParamDict1D({'A': 0}), ('A', 0), ParamDict1D()),
        (
            'paramdictNd_pop2',
            (('C', 'D'), 1),
            ParamDictND({('A', 'B'): 0}),
            (('A', 'B'), 0),
            ParamDictND(),
        ),
    ],
)
def test_paramdict_popitem_pass(request, _input, popped1, expected1, popped2, expected2):
    input = request.getfixturevalue(_input)

    value1 = input.popitem()
    assert value1 == popped1
    assert input == expected1

    value2 = input.popitem()
    assert value2 == popped2
    assert input == expected2


@pytest.mark.parametrize('_input', ['paramdict1d_emp', 'paramdictNd_emp'])
def test_paramdict_popitem_emp_keyerr(request, _input):
    input = request.getfixturevalue(_input)
    with pytest.raises(KeyError):
        input.popitem()


@pytest.mark.parametrize(
    'input, key, default, expected',
    [
        (ParamDict1D({'A': 0}), 'B', 1, ParamDict1D({'A': 0, 'B': 1})),
        (ParamDict1D({'A': 0}), 'B', 1.0, ParamDict1D({'A': 0, 'B': 1})),
        (ParamDictND({('A', 'B'): 0}), ('C', 'D'), 1, ParamDictND({('A', 'B'): 0, ('C', 'D'): 1})),
        (
            ParamDictND({('A', 'B'): 0}),
            ('C', 'D'),
            1.0,
            ParamDictND({('A', 'B'): 0, ('C', 'D'): 1.0}),
        ),
    ],
)
def test_paramdict_setdefault_pass(request, input, key, default, expected):
    input.setdefault(key, default)
    assert input == expected


@pytest.mark.parametrize('_input', [('paramdict1d_pop3'), ('paramdictNd_pop3')])
@pytest.mark.parametrize('default', ['1', True, False, int, [1, 2, 3], (1, 'A'), {1, 2}])
def test_paramdict_setdefault_value_typerr(request, _input, default):
    input = request.getfixturevalue(_input)
    with pytest.raises(TypeError):
        input.setdefault('Z', default)


@pytest.mark.parametrize(
    '_input, key',
    [
        ('paramdict1d_pop3', ('Y', 'Z')),
        ('paramdict1d_pop3', ['Y', 'Z']),
        ('paramdict1d_pop3', {'Y', 'Z'}),
        ('paramdictNd_pop3', 'A'),
        ('paramdictNd_pop3', 1),
        ('paramdictNd_pop3', int),
        ('paramdictNd_pop3', ['Y', 'Z']),
        ('paramdictNd_pop3', {'Y', 'Z'}),
        ('paramdictNd_pop3', ((0, 1), 'Z')),
        ('paramdictNd_pop3', ([0, 1], 'Z')),
    ],
)
def test_paramdict_setdefault_key_typerr(request, _input, key):
    input = request.getfixturevalue(_input)
    with pytest.raises(TypeError):
        input.setdefault(key, 1)


@pytest.mark.parametrize(
    '_input, key',
    [
        ('paramdictNd_pop3', ('X', 'Y', 'Z')),
        ('paramdictNd_pop3', ('X',)),
        ('paramdictNd_emp', ('X',)),
        ('paramdictNd_emp', ()),
    ],
)
def test_paramdictNd_setdefault_keydifflen_valerr(request, _input, key):
    input = request.getfixturevalue(_input)
    with pytest.raises(ValueError):
        input.setdefault(key, 1)


def test_paramdict_update_pass():
    class CustomKeysMapping:
        def keys(self):
            return ['E', 'F']

        def __getitem__(self, key):
            return {'E': 5, 'F': 6}[key]

    p1 = ParamDict1D({'A': 1}, key_name='K', value_name='V')
    p1.update({'B': 2})
    assert p1 == {'A': 1, 'B': 2}
    p1.update([('C', 3)], D=4)
    assert p1 == {'A': 1, 'B': 2, 'C': 3, 'D': 4}
    p1.update(CustomKeysMapping())
    assert p1 == {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 'F': 6}
    p1.update()
    assert p1 == {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 'F': 6}

    class UnhashableScalar:
        __hash__ = None  # type: ignore[assignment]

    # Unhashable keys in setitem / setdefault and fast path for existing key in setdefault
    with pytest.raises(TypeError):
        p1[['G']] = 7
    with pytest.raises(TypeError):
        p1[UnhashableScalar()] = 7
    with pytest.raises(TypeError):
        p1.setdefault(['G'], 7)
    with pytest.raises(TypeError):
        p1.setdefault(UnhashableScalar(), 7)
    assert p1.setdefault('A', 999) == 1

    pnd = ParamDictND({('A', 'B'): 1}, key_names=['K1', 'K2'], value_name='V')
    _ = pnd.subset_keys('A', '*')
    pnd.update({('C', 'D'): 2})
    assert pnd == {('A', 'B'): 1, ('C', 'D'): 2}
    pnd.update([(('E', 'F'), 3)])
    assert pnd == {('A', 'B'): 1, ('C', 'D'): 2, ('E', 'F'): 3}
    pnd.update()
    assert pnd == {('A', 'B'): 1, ('C', 'D'): 2, ('E', 'F'): 3}

    pnd_empty = ParamDictND()
    pnd_empty.update({('X', 'Y', 'Z'): 5})
    assert pnd_empty._tuplelen == 3
    del pnd_empty[('X', 'Y', 'Z')]
    assert pnd_empty._tuplelen is None

    # Overwriting existing keys preserves state without clearing cache
    pnd[('A', 'B')] = 99
    assert pnd[('A', 'B')] == 99


def test_paramdict_update_err_and_atomicity():
    p1 = ParamDict1D({'A': 1})
    with pytest.raises(TypeError):
        p1.update({'B': 2, ('C', 'D'): 3})
    assert p1 == {'A': 1}
    with pytest.raises(TypeError):
        p1.update({'B': 2, 'C': 'bad'})
    assert p1 == {'A': 1}
    with pytest.raises(TypeError):
        p1.update(ParamDictND({('C', 'D'): 3}))

    pnd = ParamDictND({('A', 'B'): 1})
    with pytest.raises(TypeError):
        pnd.update(ParamDict1D({'A': 2}))
    with pytest.raises(ValueError):
        pnd.update({('C', 'D'): 2, ('E', 'F', 'G'): 3})
    assert pnd == {('A', 'B'): 1}
    with pytest.raises(TypeError):
        pnd.update({('C', 'D'): 2, 'E': 3})
    assert pnd == {('A', 'B'): 1}
    with pytest.raises(TypeError):
        pnd.update({('C', 'D'): 'bad'})
    assert pnd == {('A', 'B'): 1}


@pytest.mark.parametrize(
    'cls, iterable',
    [(ParamDict1D, ('A', 'B')), (ParamDictND, (('A', 'B'), ('C', 'D')))],
)
def test_paramdict_fromkeys_attrerr(cls, iterable):
    with pytest.raises(AttributeError):
        cls.fromkeys(iterable)


def test_paramdict_or_ior_pass():
    p1 = ParamDict1D({'A': 1}, key_name='K', value_name='V')
    merged1 = p1 | {'B': 2}
    assert isinstance(merged1, ParamDict1D)
    assert merged1 == {'A': 1, 'B': 2}
    assert merged1.key_name == 'K'
    assert merged1.value_name == 'V'

    merged_r = {'Z': 0} | p1
    assert isinstance(merged_r, ParamDict1D)
    assert merged_r == {'Z': 0, 'A': 1}
    assert merged_r.key_name == 'K'
    assert merged_r.value_name == 'V'

    p1 |= {'C': 3}
    assert p1 == {'A': 1, 'C': 3}

    pnd = ParamDictND({('A', 'B'): 1}, key_names=['K1', 'K2'], value_name='V')
    merged_nd = pnd | {('C', 'D'): 2}
    assert isinstance(merged_nd, ParamDictND)
    assert merged_nd == {('A', 'B'): 1, ('C', 'D'): 2}
    assert merged_nd.key_names == ['K1', 'K2']
    assert merged_nd.value_name == 'V'

    merged_nd_r = {('Y', 'Z'): 0} | pnd
    assert isinstance(merged_nd_r, ParamDictND)
    assert merged_nd_r == {('Y', 'Z'): 0, ('A', 'B'): 1}
    assert merged_nd_r.key_names == ['K1', 'K2']

    pnd |= {('E', 'F'): 3}
    assert pnd == {('A', 'B'): 1, ('E', 'F'): 3}


def test_paramdict_or_ior_err():
    p1 = ParamDict1D({'A': 1})
    p2 = ParamDictND({('A', 'B'): 2})
    p3 = ParamDictND({('A', 'B', 'C'): 3})

    with pytest.raises(TypeError):
        _ = p1 | p2
    with pytest.raises(TypeError):
        _ = p2 | p1
    with pytest.raises(TypeError):
        _ = p1 | 123
    with pytest.raises(TypeError):
        _ = 123 | p1
    with pytest.raises(TypeError):
        p1 |= p2
    with pytest.raises(TypeError):
        p1 |= 123
    with pytest.raises(TypeError):
        _ = p2 | 123
    with pytest.raises(TypeError):
        _ = 123 | p2
    with pytest.raises(TypeError):
        p2 |= p1
    with pytest.raises(TypeError):
        p2 |= 123
    with pytest.raises(ValueError):
        _ = p2 | p3
    with pytest.raises(ValueError):
        p2 |= p3
