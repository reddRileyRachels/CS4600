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

def _matlang_fdiv(a, b):
    a, b = float(a), float(b)
    if b == 0.0:
        if a == 0.0 or a != a:
            return float("nan")
        negative = (a < 0) != (np.copysign(1.0, b) < 0)
        return float("-inf") if negative else float("inf")
    return a / b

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

x = 5
y = 10
sum = (x + y)
_matlang_print('Sum = ', sum)
average = _matlang_fdiv(15.0, 2.0)
_matlang_print('Average = ', average)
A = (np.array([[1, 2], [3, 4]], dtype=float)).copy()
B = (np.array([[5, 6], [7, 8]], dtype=float)).copy()
C = ((A + B)).copy()
_matlang_print('A + B:')
_matlang_print(C)
D = ((A @ B)).copy()
_matlang_print('A * B:')
_matlang_print(D)
E = ((A * 2)).copy()
_matlang_print('A * 2:')
_matlang_print(E)
T = ((A).T).copy()
_matlang_print('Transpose of A:')
_matlang_print(T)
element = _matlang_get(A, 2, 1, 37)
_matlang_print('A[2,1] = ', element)
if sum:
	_matlang_print('Sum is nonzero')
else:
	_matlang_print('Sum is zero')
count = 3
while count:
	_matlang_print('Count = ', count)
	count = (count - 1)