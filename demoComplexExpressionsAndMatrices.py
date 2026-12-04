import numpy as np

def _matlang_check_index(matrix, row, column, line):
    if not (1 <= row <= matrix.shape[0]) or not (1 <= column <= matrix.shape[1]):
        print(f"Runtime Error on line {line}: Matrix index out of bounds.")
        raise SystemExit(1)

def _matlang_get(matrix, row, column, line):
    _matlang_check_index(matrix, row, column, line)
    return matrix[row - 1, column - 1]

def _matlang_set(matrix, row, column, value, line):
    _matlang_check_index(matrix, row, column, line)
    matrix[row - 1, column - 1] = value

def _matlang_inverse(matrix, line):
    try:
        return np.linalg.inv(matrix)
    except np.linalg.LinAlgError:
        print(f"Runtime Error on line {line}: Matrix is singular and cannot be inverted.")
        raise SystemExit(1)
def _matlang_idiv(a, b, line):
    if b == 0:
        print(f"Runtime Error on line {line}: Integer division by zero.")
        raise SystemExit(1)
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q

def _matlang_fmt(v):
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    v = float(v)
    if v != v or v in (float("inf"), float("-inf")):
        return str(v)
    return np.format_float_positional(v, trim="0")

def _matlang_print(*args):
    out = ""
    for a in args:
        if isinstance(a, np.ndarray):
            if out and not out.endswith("\n"):
                out += "\n"
            out += "\n".join(" ".join(_matlang_fmt(x) for x in row) for row in a)
        elif isinstance(a, str):
            out += a
        else:
            out += _matlang_fmt(a)
    print(out)

_matlang_print((1 + _matlang_idiv((3 * 4), 2, 4)))
A = (np.array([[1, 2], [3, 4]], dtype=float)).copy()
_matlang_print('A = ', A)
_matlang_set(A, 1, 1, 6.0, 9)
_matlang_print('After basic assignment: ', A)
F = 2
G = 3
_matlang_set(A, (F - 1), (G + (4 - 6)), 1.0, 13)
_matlang_print('After assignment with arithmetic: ', A)
B = (np.array([[1, 2], [3, 4]], dtype=float)).copy()
C = 6
D = 2
E = (C + _matlang_idiv(D, 2, 20))
_matlang_print("Unary-Transpose-Multiplicative-Additive: -B' * (C + D / 2) = ", (-(B).T * float(E)))
A = (np.array([[1, 2], [3, 4]], dtype=float)).copy()
_matlang_print('inverse(transpose(A)): ', (_matlang_inverse(A, 25)).T)