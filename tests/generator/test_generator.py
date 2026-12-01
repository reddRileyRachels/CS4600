import pytest
from src.generator.generator import Generator, IDIV_HELPER, FDIV_HELPER
from src.ast import ast_node as nodes
from src.parser.parser import Parser
from src.lexer.lexer import lexer

def expr(source):
    """Lex `source` and parse it as a single expression."""
    return Parser(lexer(source)).parse_expression()

def literal(value):
    return nodes.LiteralExpr(1, value)

def variable(name):
    return nodes.VariableExpr(1, name)

def unary(operator, operand):
    return nodes.UnaryExpr(1, operand, operator)

def binary(left, operator, right):
    return nodes.BinaryExpr(1, left, operator, right)

def test_generate_literal():
    generator = Generator()
    assert generator.generate_expression(literal(5)) == "5"

def test_generate_variable():
    generator = Generator()
    assert generator.generate_expression(variable("x")) == "x"

@pytest.mark.parametrize("operator, value, expected", [
    ("-", 5, "-5"),
])
def test_generate_unary(operator, value, expected):
    generator = Generator()
    expression = unary(operator, literal(value))
    assert generator.generate_expression(expression) == expected

@pytest.mark.parametrize("operator, expected", [
    ("+", "(5 + 3)"),
    ("-", "(5 - 3)"),
    ("*", "(5 * 3)"),
])
def test_generate_binary_operators(operator, expected):
    generator = Generator()
    expression = binary(literal(5), operator, literal(3))
    assert generator.generate_expression(expression) == expected

def test_generate_integer_division():
    generator = Generator()
    expression = binary(literal(5), "/", literal(3))
    assert generator.generate_expression(expression) == '_matlang_idiv(5, 3, 1)'

def test_generate_integer_division_negative_result():
    generator = Generator()
    expression = binary(literal(-5), "/", literal(3))
    assert generator.generate_expression(expression) == '_matlang_idiv(-5, 3, 1)'

def test_generate_integer_division_negative_operands():
    generator = Generator()
    expression = binary(literal(-5), "/", literal(-3))
    assert generator.generate_expression(expression) == '_matlang_idiv(-5, -3, 1)'

def test_generate_float_division():
    generator = Generator()
    expression = binary(literal(5.0), "/", literal(3.0))
    assert generator.generate_expression(expression) == '_matlang_fdiv(5.0, 3.0)'

def test_generate_binary_with_variables():
    generator = Generator()
    expression = binary(variable("x"), "+", variable("y"))
    assert generator.generate_expression(expression) == "(x + y)"

def test_generate_declaration():
    generator = Generator()
    node = nodes.DeclarationStmt(1, "int", "x", literal(5))
    generator.generate_declaration(node)
    assert generator.output == ["x = 5"]
    assert generator.variable_types == {"x": "int"}

def test_generate_assignment():
    generator = Generator()
    node = nodes.AssignmentStmt(1, "x", literal(10))
    generator.generate_assignment(node)
    assert generator.output == ["x = 10"]

def test_generate_print():
    generator = Generator()
    node = nodes.PrintStmt(1, [literal(5), variable("x")])
    generator.generate_print(node)
    assert generator.output == ['_matlang_print(5, x)']

def test_generate_if():
    generator = Generator()
    node = nodes.IfStmt(
        1,
        literal(True),
        nodes.BlockStmt(1, [nodes.PrintStmt(1, [literal(1)])])
    )
    generator.generate_if(node)
    assert generator.output == [
        "if True:",
        '\t_matlang_print(1)'
    ]

def test_generate_if_else():
    generator = Generator()
    node = nodes.IfStmt(
        1,
        literal(True),
        nodes.BlockStmt(1, [nodes.PrintStmt(1, [literal(1)])]),
        nodes.BlockStmt(1, [nodes.PrintStmt(1, [literal(2)])])
    )
    generator.generate_if(node)
    assert generator.output == [
        "if True:",
        '\t_matlang_print(1)',
        "else:",
        '\t_matlang_print(2)'
    ]

def test_generate_empty_if():
    generator = Generator()
    node = nodes.IfStmt(
        1,
        literal(True),
        nodes.BlockStmt(1, [])
    )
    generator.generate_if(node)
    assert generator.output == [
        "if True:",
        "\tpass"
    ]

def test_generate_empty_if_else():
    generator = Generator()
    node = nodes.IfStmt(
        1,
        literal(True),
        nodes.BlockStmt(1, []),
        nodes.BlockStmt(1, [])
    )
    generator.generate_if(node)
    assert generator.output == [
        "if True:",
        "\tpass",
        "else:",
        "\tpass"
    ]

def test_generate_empty_while():
    generator = Generator()
    node = nodes.WhileStmt(
        1,
        literal(True),
        nodes.BlockStmt(1, [])
    )
    generator.generate_while(node)
    assert generator.output == [
        "while True:",
        "\tpass"
    ]

def test_generate_while():
    generator = Generator()
    node = nodes.WhileStmt(
        1,
        literal(True),
        nodes.BlockStmt(1, [nodes.PrintStmt(1, [literal(1)])])
    )
    generator.generate_while(node)
    assert generator.output == [
        "while True:",
        '\t_matlang_print(1)'
    ]

def test_generate_block():
    generator = Generator()
    node = nodes.BlockStmt(1, [
        nodes.AssignmentStmt(1, "x", literal(1)),
        nodes.PrintStmt(1, [variable("x")])
    ])
    generator.generate_block(node)
    assert generator.output == [
        "x = 1",
        '_matlang_print(x)'
    ]

def test_increase_indent():
    generator = Generator()
    generator.increase_indent()
    assert generator.indent_level == 1

def test_decrease_indent():
    generator = Generator()
    generator.indent_level = 2
    generator.decrease_indent()
    assert generator.indent_level == 1

def test_decrease_indent_does_not_go_below_zero():
    generator = Generator()
    generator.decrease_indent()
    assert generator.indent_level == 0

def test_emit_line():
    generator = Generator()
    generator.indent_level = 2
    generator.emit_line("print(5)")
    assert generator.output == ["\t\tprint(5)"]

def test_generate_program():
    generator = Generator()
    program = nodes.Program([
        nodes.DeclarationStmt(1, "int", "x", literal(5)),
        nodes.PrintStmt(1, [variable("x")])
    ])
    result = generator.generate(program)
    assert 'x = 5\n_matlang_print(x)' in result

def test_generate_print_string():
    generator = Generator()
    node = nodes.PrintStmt(1, [literal("Hello")])
    generator.generate_print(node)
    assert generator.output == ['_matlang_print(\'Hello\')']

def test_generate_string_literal():
    generator = Generator()
    assert generator.generate_expression(literal("Hello")) == "'Hello'"

def test_get_expression_type_integer_literal():
    generator = Generator()
    assert generator.get_expression_type(literal(5)) == "int"

def test_get_expression_type_float_literal():
    generator = Generator()
    assert generator.get_expression_type(literal(5.0)) == "float"

def test_get_expression_type_string_literal():
    generator = Generator()
    assert generator.get_expression_type(literal("Hello")) == "string"

def test_get_expression_type_boolean_literal():
    generator = Generator()
    assert generator.get_expression_type(literal(True)) == "bool"

def test_get_expression_type_declared_variable():
    generator = Generator()
    generator.generate_declaration(
        nodes.DeclarationStmt(1, "int", "x", literal(5))
    )
    assert generator.get_expression_type(variable("x")) == "int"

def test_get_expression_type_integer_binary():
    generator = Generator()
    expression = binary(literal(5), "+", literal(3))
    assert generator.get_expression_type(expression) == "int"

def test_get_expression_type_float_binary():
    generator = Generator()
    expression = binary(literal(5.0), "+", literal(3))
    assert generator.get_expression_type(expression) == "float"

def test_get_expression_type_integer_division():
    generator = Generator()
    expression = binary(literal(5), "/", literal(3))
    assert generator.get_expression_type(expression) == "int"

def test_get_expression_type_float_division():
    generator = Generator()
    expression = binary(literal(5.0), "/", literal(3))
    assert generator.get_expression_type(expression) == "float"

def test_generate_resets_state():
    generator = Generator()
    program = nodes.Program([
        nodes.DeclarationStmt(1, "int", "x", literal(5))
    ])
    generator.generate(program)

    second_program = nodes.Program([
        nodes.PrintStmt(1, [literal(10)])
    ])
    result = generator.generate(second_program)

    assert '_matlang_print(10)' in result
    assert generator.variable_types == {}
    assert generator.indent_level == 0

@pytest.mark.parametrize("left, right, expected", [
    (5, 3, 1),
    (-5, 3, -1),
    (5, -3, -1),
    (-5, -3, 1),
])

def test_integer_division_runtime(left, right, expected):
    generator = Generator()
    expression = binary(literal(left), "/", literal(right))
    generated = generator.generate_expression(expression)
    namespace = {}                                   # new
    exec(IDIV_HELPER, namespace)                     # new: defines _matlang_idiv
    assert eval(generated, namespace) == expected

def test_matrix_declaration_copy():
    source = """
    matrix<2,2> A;
    matrix<2,2> B = A;
    """

    program = Parser(lexer(source)).parse_program()

    generator = Generator()
    output = generator.generate(program)

    assert "B = (A).copy()" in output


def test_generate_matrix_assignment_copy():
    generator = Generator()
    source = """
    matrix<2,2> A;
    matrix<2,2> B;
    B = A;
    """

    program = Parser(lexer(source)).parse_program()

    output = generator.generate(program)

    assert "B = (A).copy()" in output

def test_scalar_assignment_does_not_copy():
    source = """
    int A = 5;
    int B;
    B = A;
    """

    program = Parser(lexer(source)).parse_program()

    generator = Generator()
    output = generator.generate(program)

    assert "B = A" in output
    assert "B = (A).copy()" not in output

def test_uninitialized_variable_generates_none():
    source = "int x;"
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "x = None" in output

def test_uninitialized_matrix_generates_none():
    source = "matrix<2,2> A;"
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "A = None" in output

def test_matrix_declaration_copy_binary_expression():
    source = """
    matrix<2,2> A;
    matrix<2,2> B;
    matrix<2,2> C = A + B;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "C = ((A + B)).copy()" in output

def test_matrix_assignment_copy_binary_expression():
    source = """
    matrix<2,2> A;
    matrix<2,2> B;
    matrix<2,2> C;
    C = A + B;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "C = ((A + B)).copy()" in output

def test_generate_matrix_literal_2x2():
    node = expr("[1, 2; 3, 4]")
    generator = Generator()
    output = generator.generate_expression(node)
    assert output == "np.array([[1, 2], [3, 4]], dtype=float)"

def test_generate_matrix_literal_4x1():
    node = expr("[1; 2; 3; 4]")
    generator = Generator()
    output = generator.generate_expression(node)
    assert output == "np.array([[1], [2], [3], [4]], dtype=float)"

def test_generate_matrix_declaration_literal_initializer():
    source = """
    matrix<2,2> A = [1, 2; 3, 4];
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert (
        "A = (np.array([[1, 2], [3, 4]], dtype=float)).copy()"
    ) in output

def test_generate_matrix_access_literal_indices():
    node = expr("A[1, 2]")
    generator = Generator()
    output = generator.generate_expression(node)
    assert f"_matlang_get(A, 1, 2, 1)" in output

def test_generate_matrix_access_variable_indices():
    node = expr("A[i, j]")
    generator = Generator()
    output = generator.generate_expression(node)
    assert f"_matlang_get(A, i, j, 1)" in output

def test_generate_matrix_indexed_assignment_literals():
    source = """
    matrix<2,2> A;
    A[1,2] = 5.0;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assignment = program.statements[1]
    line = assignment.target.line
    assert f"_matlang_set(A, 1, 2, 5.0, {line})" in output

def test_generate_matrix_indexed_assignment_variables():
    source = """
    matrix<2,2> A;
    int i = 1;
    int j = 2;
    A[i, j] = 5.0;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assignment = program.statements[3]
    line = assignment.target.line
    assert f"_matlang_set(A, i, j, 5.0, {line})" in output

def test_generate_matrix_indexed_assignment_mixed_indices():
    source = """
    matrix<2,2> A;
    int i = 1;
    A[i, 1] = 6.0;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assignment = program.statements[2]
    line = assignment.target.line
    assert f"_matlang_set(A, i, 1, 6.0, {line})" in output

def test_generate_matrix_transpose():
    node = expr("A'")
    generator = Generator()
    output = generator.generate_expression(node)
    assert output == "(A).T"

def test_generate_matrix_expression_transpose():
    node = expr("(A + B)'")
    generator = Generator()
    output = generator.generate_expression(node)
    assert output == "((A + B)).T"

def test_generate_matrix_multiplication():
    source = """
    matrix<2,3> A;
    matrix<3,2> B;
    matrix<2,2> C = A * B;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "C = ((A @ B)).copy()" in output

def test_generate_matrix_multiplication_scalar():
    source = """
    matrix<2,2> A;
    matrix<2,2> B = A * 2;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "B = ((A * 2)).copy()" in output

def test_generate_matrix_division_scalar():
    source = """
    matrix<2,2> A = [2,4;6,8];
    matrix<2,2> B = A / 2;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "B = ((A / 2)).copy()" in output

def test_generate_matrix_unary_negation():
    source = """
    matrix<2,2> A = [1,2;3,4];
    matrix<2,2> B = -A;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "B = (-A).copy()" in output

def test_generate_matrix_addition():
    source = """
    matrix<2,2> A;
    matrix<2,2> B;
    matrix<2,2> C = A + B;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "C = ((A + B)).copy()" in output

def test_generate_matrix_subtraction():
    source = """
    matrix<2,2> A = [1,2;3,4];
    matrix<2,2> B = [5,6;7,8];
    matrix<2,2> C = A - B;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "C = ((A - B)).copy()" in output

def test_generate_rows():
    source = """
    matrix<2,3> A;
    int r = rows(A);
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "r = (A).shape[0]" in output

def test_generate_columns():
    source = """
    matrix<2,3> A;
    int c = cols(A);
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "c = (A).shape[1]" in output

def test_generate_determinant():
    source = """
    matrix<2,2> A;
    float d = determinant(A);
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "d = np.linalg.det(A)" in output

def test_generate_inverse():
    source = """
    matrix<2,2> A;
    matrix<2,2> I = inverse(A);
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "_matlang_inverse(A, 3)" in output

def test_generate_toFloat():
    source = """
    int A  = 6;
    float F = toFloat(A);
    """
    generator = Generator()
    program = Parser(lexer(source)).parse_program()
    output = generator.generate(program)
    assert "F = float(A)" in output

def test_generate_toInt():
    source = """
    float A = 6.0;
    int I = toInt(A);
    """
    generator = Generator()
    program = Parser(lexer(source)).parse_program()
    output = generator.generate(program)
    assert "I = int(A)" in output

def test_generate_inverse_matrix_multiplication():
    source = """
    matrix<2,2> A;
    matrix<2,2> B;
    matrix<2,2> C = inverse(A) * B;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "_matlang_inverse(A, 4)" in output

def test_generate_matrix_access_uses_runtime_check():
    source = """
    matrix<2,2> A;
    float x = A[1,2];
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assert "_matlang_get(A, 1, 2," in output

def test_generate_matrix_assignment_uses_runtime_check():
    source = """
    matrix<2,2> A = [1,2;3,4];
    float x = 6.0;
    A[1,2] = x;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    assignment = program.statements[2]
    line = assignment.target.line
    assert f"_matlang_set(A, 1, 2, x, {line})" in output
    namespace = {}
    exec(output, namespace)
    assert namespace["A"][0, 1] == 6.0

def test_runtime_matrix_access_valid_indices():
    source = """
    matrix<2,2> A = [1,2;3,4];
    int i = 2;
    float x = A[i,2];
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    namespace = {}
    exec(output, namespace)
    assert namespace["x"] == 4.0

def test_runtime_matrix_access_invalid_row(capsys):
    source = """
    matrix<2,2> A = [1,2;3,4];
    int i = 3;
    float x = A[i,1];
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    namespace = {}
    with pytest.raises(SystemExit):
        exec(output, namespace)
    captured = capsys.readouterr()
    assert "Runtime Error on line 4" in captured.out
    assert "Matrix index out of bounds" in captured.out

def test_runtime_matrix_access_invalid_column(capsys):
    source = """
    matrix<2,2> A = [1,2;3,4];
    int i = 3;
    float x = A[1,i];
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    namespace = {}
    with pytest.raises(SystemExit):
        exec(output, namespace)
    captured = capsys.readouterr()
    assert "Runtime Error on line 4" in captured.out
    assert "Matrix index out of bounds" in captured.out

def test_runtime_matrix_assignment_invalid_index(capsys):
    source = """
    matrix<2,2> A = [1,2;3,4];
    int i = 3;
    A[i,1] = 6.0;
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    namespace = {}
    with pytest.raises(SystemExit):
        exec(output, namespace)
    captured = capsys.readouterr()
    assert "Runtime Error on line 4" in captured.out
    assert "Matrix index out of bounds" in captured.out

def test_runtime_matrix_invalid_index_constant_index(capsys):
    source = """
    matrix<2,2> A = [1,2;3,4];
    float x = A[3,1];
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    namespace = {}
    with pytest.raises(SystemExit):
        exec(output, namespace)
    captured = capsys.readouterr()
    assert "Runtime Error on line 3" in captured.out
    assert "Matrix index out of bounds" in captured.out

def test_runtime_singular_matrix_inverse(capsys):
    source = """
    matrix<2,2> A = [1,2;2,4];
    matrix<2,2> B = inverse(A);
    """
    program = Parser(lexer(source)).parse_program()
    generator = Generator()
    output = generator.generate(program)
    namespace = {}
    with pytest.raises(SystemExit):
        exec(output, namespace)
    captured = capsys.readouterr()
    assert "Runtime Error on line 3" in captured.out
    assert "singular" in captured.out
