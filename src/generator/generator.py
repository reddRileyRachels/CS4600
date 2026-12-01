from src.ast import ast_node as nodes
from src.semantic.type import MatrixType, IntType, FloatType
import keyword

RESERVED_NAMES = {"np", "abs", "SystemExit", "int", "float", "print"}

IDIV_HELPER = '''def _matlang_idiv(a, b, line):
    if b == 0:
        print(f"Runtime Error on line {line}: Integer division by zero.")
        raise SystemExit(1)
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q
'''

FDIV_HELPER = '''def _matlang_fdiv(a, b):
    a, b = float(a), float(b)
    if b == 0.0:
        if a == 0.0 or a != a:
            return float("nan")
        negative = (a < 0) != (np.copysign(1.0, b) < 0)
        return float("-inf") if negative else float("inf")
    return a / b
'''
PRINT_HELPER = '''def _matlang_fmt(v):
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
            if out and not out.endswith("\\n"):
                out += "\\n"
            out += "\\n".join(" ".join(_matlang_fmt(x) for x in row) for row in a)
        elif isinstance(a, str):
            out += a
        else:
            out += _matlang_fmt(a)
    print(out)
'''

class Generator:
    def __init__(self):
        self.output = []
        self.indent_level = 0
        self.scopes = [{}]
        self.used_names = set()
        self.variable_types = {}

    def generate(self, program):
        self.output = []
        self.indent_level = 0
        self.scopes = [{}]
        self.used_names = set()     #uses scope
        self.variable_types = {}
        self.uses_matrix_indexing = False
        self.uses_inverse = False
        self.uses_idiv = False
        self.uses_fdiv = False
        self.uses_print = False

        for statement in program.statements:
            self.generate_statement(statement)

        body = self.output
        self.output = [
            "import numpy as np",
            ""
        ]

        # validates both indices of matrix input
        if self.uses_matrix_indexing:
            helpers = [
                "import numpy as np",
                ""
                "def _matlang_check_index(matrix, row, column, line):",
                "    if not (1 <= row <= matrix.shape[0]) or not (1 <= column <= matrix.shape[1]):",
                '        print(f"Runtime Error on line {line}: Matrix index out of bounds.")',
                "        raise SystemExit(1)",
                "",
                "def _matlang_get(matrix, row, column, line):",
                "    _matlang_check_index(matrix, row, column, line)",
                "    return matrix[row - 1, column - 1]",
                "",
                "def _matlang_set(matrix, row, column, value, line):",
                "    _matlang_check_index(matrix, row, column, line)",
                "    matrix[row - 1, column - 1] = value",
                ""
            ]
            self.output.extend(helpers)
        
        if self.uses_inverse == True:
            inverse_helper = [
                "def _matlang_inverse(matrix, line):",
                "    try:",
                "        return np.linalg.inv(matrix)",
                "    except np.linalg.LinAlgError:",
                '        print(f"Runtime Error on line {line}: Matrix is singular and cannot be inverted.")',
                "        raise SystemExit(1)",
            ]
            self.output.extend(inverse_helper)
            
        if self.uses_idiv:
            self.output.append(IDIV_HELPER)
        if self.uses_fdiv:
            self.output.append(FDIV_HELPER)
        if self.uses_print:
            self.output.append(PRINT_HELPER)

        self.output.extend(body)

        return "\n".join(self.output)

    def generate_statement(self, statement):
        if isinstance(statement, nodes.DeclarationStmt):
            self.generate_declaration(statement)
        elif isinstance(statement, nodes.AssignmentStmt):
            self.generate_assignment(statement)
        elif isinstance(statement, nodes.PrintStmt):
            self.generate_print(statement)
        elif isinstance(statement, nodes.IfStmt):
            self.generate_if(statement)
        elif isinstance(statement, nodes.WhileStmt):
            self.generate_while(statement)
        elif isinstance(statement, nodes.BlockStmt):
            self.generate_block(statement)

    def generate_expression(self, expression):
        if isinstance(expression, nodes.LiteralExpr):
            return self.generate_literal(expression)
        elif isinstance(expression, nodes.VariableExpr):
            return self.generate_variable(expression)
        elif isinstance(expression, nodes.UnaryExpr):
            return self.generate_unary(expression)
        elif isinstance(expression, nodes.BinaryExpr):
            return self.generate_binary(expression)
        elif isinstance(expression, nodes.MatrixLiteralExpr):
            return self.generate_matrix_literal(expression)
        elif isinstance(expression, nodes.MatrixAccessExpr):
            return self.generate_matrix_access(expression)
        elif isinstance(expression, nodes.TransposeExpr):
            return self.generate_transpose(expression)
        elif isinstance(expression, nodes.CallExpr):
            return self.generate_call(expression)

    def emit_line(self, code):
        self.output += ["\t" * self.indent_level + code]

    def increase_indent(self):
        self.indent_level += 1

    def decrease_indent(self):
        if self.indent_level >= 1:
            self.indent_level -= 1
        else:
            self.indent_level = 0

    def generate_declaration(self, node):
        declared_type = node.declared_type
        if node.initializer is not None:
            initializer = self.generate_expression_for(node.initializer, declared_type)
            if isinstance(declared_type, MatrixType):
                initializer = f"({initializer}).copy()"
        else:
            initializer = "None"
        py_name = self.declare(node.declared_identifier, declared_type)   # after the initializer
        self.emit_line(f"{py_name} = {initializer}")

    def generate_assignment(self, node):
        target = node.target

        if isinstance(target, nodes.MatrixAccessExpr):
            self.uses_matrix_indexing = True
            matrix = self.lookup(target.matrix_name)[0]
            row = self.generate_expression(target.row_index)
            column = self.generate_expression(target.column_index)
            value = self.generate_expression_for(node.value, FloatType())
            self.emit_line(f"_matlang_set({matrix}, {row}, {column}, {value}, {target.line})")
            return

        name = target.identifier if isinstance(target, nodes.VariableExpr) else target
        py_name, target_type = self.lookup(name)
        value = self.generate_expression_for(node.value, target_type)
        if isinstance(target_type, MatrixType):
            value = f"({value}).copy()"
        self.emit_line(f"{py_name} = {value}")

    def generate_print(self, node):
        arguments_list = []
        for argument in node.arguments:
            arguments_list.append(self.generate_expression(argument))

        arguments_string = ", ".join(arguments_list)
        self.uses_print = True
        self.emit_line(f"_matlang_print({arguments_string})")

    def generate_if(self, node):
        condition = self.generate_expression(node.condition)

        self.emit_line(f"if {condition}:")
        self.increase_indent()

        previous_output_length = len(self.output)
        self.generate_statement(node.then_branch)

        if len(self.output) == previous_output_length:
            self.emit_line("pass")

        self.decrease_indent()

        if node.else_branch is not None:
            self.emit_line("else:")
            self.increase_indent()

            previous_output_length = len(self.output)
            self.generate_statement(node.else_branch)

            if len(self.output) == previous_output_length:
                self.emit_line("pass")

            self.decrease_indent()

    def generate_while(self, node):
        condition = self.generate_expression(node.condition)

        self.emit_line(f"while {condition}:")
        self.increase_indent()

        previous_output_length = len(self.output)
        self.generate_statement(node.loop_body)

        if len(self.output) == previous_output_length:
            self.emit_line("pass")

        self.decrease_indent()

    def generate_block(self, node):
        self.scopes.append({})
        for statement in node.statements:
            self.generate_statement(statement)
        self.scopes.pop()

    def generate_literal(self, node):
        if isinstance(node.value, str):
            return repr(node.value)

        return str(node.value)

    def generate_variable(self, node):
        return self.lookup(node.identifier)[0]

    def generate_unary(self, node):
        operator = node.operator
        operand = self.generate_expression(node.operand)
        return f"{operator}{operand}"

    def generate_binary(self, node):
        left = self.generate_expression(node.left_operand)
        operator = node.operator
        right = self.generate_expression(node.right_operand)
        left_type = self.get_expression_type(node.left_operand)
        right_type = self.get_expression_type(node.right_operand)

        # matrix multiplication
        if operator == "*" and isinstance(left_type, MatrixType) and isinstance(right_type, MatrixType):
            return f"({left} @ {right})"

        # integer division
        if operator == "/":
            if left_type == "int" and right_type == "int":
                self.uses_idiv = True
                return f"_matlang_idiv({left}, {right}, {node.line})"
            if left_type == "float" and right_type == "float":
                self.uses_fdiv = True
                return f"_matlang_fdiv({left}, {right})"
            return f"({left} / {right})"      # matrix / float: element-wise in numpy
        return f"({left} {operator} {right})"

    def get_expression_type(self, expression):
        if isinstance(expression, nodes.LiteralExpr):
            if isinstance(expression.value, bool):
                return "bool"
            elif isinstance(expression.value, int):
                return "int"
            elif isinstance(expression.value, float):
                return "float"
            elif isinstance(expression.value, str):
                return "string"

        elif isinstance(expression, nodes.VariableExpr):
            return self.scalar_name(self.lookup(expression.identifier)[1])

        elif isinstance(expression, nodes.VariableExpr):
            return self.lookup(expression.identifier)[1]

        elif isinstance(expression, nodes.MatrixLiteralExpr):
            return MatrixType(len(expression.rows), len(expression.rows[0]))

        elif isinstance(expression, nodes.MatrixAccessExpr):
            return FloatType()

        elif isinstance(expression, nodes.TransposeExpr):
            t = self.get_expression_type(expression.operand)
            if isinstance(t, MatrixType):
                return MatrixType(t.cols, t.rows)

        elif isinstance(expression, nodes.CallExpr):
            name = expression.function_name
            if name in ("rows", "cols", "toInt"):
                return "int"
            if name in ("determinant", "toFloat"):
                return "float"
            if name == "inverse":
                return self.get_expression_type(expression.arguments[0])

        elif isinstance(expression, nodes.UnaryExpr):
            return self.get_expression_type(expression.operand)

        elif isinstance(expression, nodes.BinaryExpr):
            left = self.get_expression_type(expression.left_operand)
            right = self.get_expression_type(expression.right_operand)
            op = expression.operator
            if isinstance(left, MatrixType) and isinstance(right, MatrixType):
                if op in ("+", "-"):
                    return MatrixType(left.rows, left.cols)
                if op == "*":
                    return MatrixType(left.rows, right.cols)
            elif isinstance(left, MatrixType):       # matrix * scalar, matrix / scalar
                return MatrixType(left.rows, left.cols)
            elif isinstance(right, MatrixType):      # scalar * matrix
                return MatrixType(right.rows, right.cols)
            return left                              # scalar op scalar: §5.2 makes both sides the same type

        return None

    def generate_matrix_literal(self, node):
        rows = []
        for row in node.rows:
            elements = [
                self.generate_expression(element)
                for element in row
            ]
            rows.append(f"[{', '.join(elements)}]")
        return f"np.array([{', '.join(rows)}], dtype=float)"

    def generate_matrix_access(self, node):
        self.uses_matrix_indexing = True
        matrix = self.lookup(node.matrix_name)[0]
        row = self.generate_expression(node.row_index)
        column = self.generate_expression(node.column_index)
        line = node.line
        return f"_matlang_get({matrix}, {row}, {column}, {line})"

    def generate_transpose(self, node):
        operand = self.generate_expression(node.operand)
        return f"({operand}).T"

    def generate_call(self, node):
        function_name = node.function_name
        arguments = [
            self.generate_expression(argument)
            for argument in (node.arguments or [])
        ]
        argument = arguments[0]
        if function_name == "rows":
            return f"({argument}).shape[0]"
        elif function_name == "cols":
            return f"({argument}).shape[1]"
        elif function_name == "determinant":
            return f"np.linalg.det({argument})"
        elif function_name == "inverse":
            self.uses_inverse = True
            return f"_matlang_inverse({argument}, {node.line})"
        elif function_name == "toFloat":
            return f"float({argument})"
        elif function_name == "toInt":
            return f"int({argument})"
        else:
            raise ValueError(f"Unknown function: {function_name}")
    
    def declare(self, name, declared_type):
        py_name = name
        if (name in RESERVED_NAMES or keyword.iskeyword(name)
                or name.startswith("_matlang_") or name in self.used_names):
            k = 1
            while f"{name}__{k}" in self.used_names:
                k += 1
            py_name = f"{name}__{k}"
        self.used_names.add(py_name)
        self.scopes[-1][name] = (py_name, declared_type)
        self.variable_types[name] = declared_type      # kept for the older tests
        return py_name

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return (name, None)        # undeclared: semantic analysis reports it, not codegen

    def default_value(self, declared_type):
        if isinstance(declared_type, MatrixType):
            return f"np.zeros(({declared_type.rows}, {declared_type.cols}))"
        if isinstance(declared_type, FloatType):
            return "0.0"
        return "0"

    def generate_expression_for(self, expression, target_type):
        # §4.3 rule 3: an int literal assigned to a float target becomes a float
        if isinstance(target_type, FloatType) or target_type == "float":
            inner, negate = expression, False
            if isinstance(inner, nodes.UnaryExpr) and inner.operator == "-":
                inner, negate = inner.operand, True
            if isinstance(inner, nodes.LiteralExpr) and isinstance(inner.value, int):
                text = repr(float(inner.value))
                return f"(-{text})" if negate else text
        return self.generate_expression(expression)

    @staticmethod
    def scalar_name(t):
        if isinstance(t, IntType):
            return "int"
        if isinstance(t, FloatType):
            return "float"
        return t          # MatrixType, a string, or None pass through