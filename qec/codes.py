"""Two small stabilizer codes for teaching quantum error correction.

Pauli strings use the letters I, X, Y, Z, one per qubit, qubit 0 first. Phases are ignored throughout.

repetition-3
    3-qubit bit-flip code. Z-checks ZZI and IZZ detect any single X error. Z errors are invisible to it,
    and a single Z flips the logical state, which is why this code alone does not protect a qubit.

rotated-surface-3
    The [[9,1,3]] rotated surface code. Data qubits sit on a 3x3 grid, numbered row by row:

        0 1 2
        3 4 5
        6 7 8

    Four weight-4 plaquettes alternate X and Z like a chessboard; weight-2 X checks sit on the top and
    bottom edges and weight-2 Z checks on the left and right edges. Logical X runs down the left column,
    logical Z along the top row. Distance 3: every single-qubit X, Y or Z error is corrected.
"""
from functools import lru_cache
from itertools import combinations, product

CODES = {
    "repetition-3": {
        "n": 3,
        "stabilizers": ["ZZI", "IZZ"],
        "logical_x": "XXX",
        "logical_z": "ZII",
    },
    "rotated-surface-3": {
        "n": 9,
        "stabilizers": [
            # X-type: plaquettes {0,1,3,4}, {4,5,7,8}; top edge {1,2}; bottom edge {6,7}
            "XXIXXIIII",
            "IIIIXXIXX",
            "IXXIIIIII",
            "IIIIIIXXI",
            # Z-type: plaquettes {1,2,4,5}, {3,4,6,7}; left edge {0,3}; right edge {5,8}
            "IZZIZZIII",
            "IIIZZIZZI",
            "ZIIZIIIII",
            "IIIIIZIIZ",
        ],
        "logical_x": "XIIXIIXII",
        "logical_z": "ZZZIIIIII",
    },
}

_PRODUCT = {
    ("I", "I"): "I", ("I", "X"): "X", ("I", "Y"): "Y", ("I", "Z"): "Z",
    ("X", "I"): "X", ("X", "X"): "I", ("X", "Y"): "Z", ("X", "Z"): "Y",
    ("Y", "I"): "Y", ("Y", "X"): "Z", ("Y", "Y"): "I", ("Y", "Z"): "X",
    ("Z", "I"): "Z", ("Z", "X"): "Y", ("Z", "Y"): "X", ("Z", "Z"): "I",
}


def _code(code):
    if not isinstance(code, str) or code not in CODES:
        raise ValueError(f"unknown code {code!r}; choose one of: {', '.join(sorted(CODES))}")
    return CODES[code]


def _pauli(code, pauli, what="error"):
    n = _code(code)["n"]
    if not isinstance(pauli, str):
        raise ValueError(f"{what} must be a Pauli string such as {'X' + 'I' * (n - 1)!r}")
    p = pauli.strip().upper()
    if len(p) != n:
        raise ValueError(f"{what} {pauli!r} has length {len(p)}; {code} has {n} qubits")
    bad = sorted(set(p) - set("IXYZ"))
    if bad:
        raise ValueError(f"{what} {pauli!r} contains {''.join(bad)!r}; use only I, X, Y, Z")
    return p


def _anticommute(a, b):
    """True if Pauli strings a and b anticommute (they differ, both non-I, on an odd number of qubits)."""
    return sum(1 for x, y in zip(a, b) if x != "I" and y != "I" and x != y) % 2 == 1


def _multiply(a, b):
    return "".join(_PRODUCT[x, y] for x, y in zip(a, b))


def _syndrome(stabs, p):
    return tuple(int(_anticommute(s, p)) for s in stabs)


def stabilizers(code):
    """The code's stabilizer generators, as Pauli strings."""
    return list(_code(code)["stabilizers"])


def syndrome(code, error):
    """Bit i is 1 if the error anticommutes with stabilizer generator i."""
    return list(_syndrome(_code(code)["stabilizers"], _pauli(code, error)))


@lru_cache(maxsize=None)
def _table(code):
    """Lowest-weight error for each syndrome: weight 0 and 1 first, then 2, then higher only if needed."""
    c = CODES[code]
    n, stabs = c["n"], c["stabilizers"]
    table = {}
    for w in range(n + 1):
        for qubits in combinations(range(n), w):
            for letters in product("XYZ", repeat=w):
                e = ["I"] * n
                for q, l in zip(qubits, letters):
                    e[q] = l
                table.setdefault(_syndrome(stabs, "".join(e)), "".join(e))
        if len(table) == 2 ** len(stabs):  # every syndrome has its lowest-weight error
            break
    return table


def decode(code, syndrome):
    """Minimum-weight correction for a syndrome (list of 0/1, one per stabilizer generator)."""
    stabs = _code(code)["stabilizers"]
    if not isinstance(syndrome, (list, tuple)) or len(syndrome) != len(stabs):
        raise ValueError(f"syndrome must be a list of {len(stabs)} bits (0 or 1) for {code}")
    if any(isinstance(b, bool) or b not in (0, 1) for b in syndrome):
        raise ValueError(f"syndrome {list(syndrome)!r} must contain only 0 and 1")
    s = tuple(int(b) for b in syndrome)
    correction = _table(code).get(s)
    if correction is None:
        raise ValueError(f"syndrome {list(s)!r} cannot occur for {code}")
    return {"correction": correction, "weight": sum(1 for x in correction if x != "I")}


def decode_check(code, error):
    """Measure the error's syndrome, decode it, and say whether error x correction is a logical error."""
    c = _code(code)
    e = _pauli(code, error)
    s = syndrome(code, e)
    correction = decode(code, s)["correction"]
    residual = _multiply(e, correction)
    logical = _anticommute(residual, c["logical_x"]) or _anticommute(residual, c["logical_z"])
    return {"syndrome": s, "correction": correction, "residual": residual, "logical_error": logical}
