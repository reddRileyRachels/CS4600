import io
import contextlib

from src.ast import ast_node as n
from src.generator.generator import Generator
from src.semantic.type import IntType, MatrixType, FloatType


def run(statements):
    code = Generator().generate(n.Program(statements))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(code, {})
    return buf.getvalue()


def test_copy_semantics_and_one_based_indexing():
    lit = lambda v: n.LiteralExpr(1, v)
    prog = [
        n.DeclarationStmt(1, MatrixType(2, 2), "A",
            n.MatrixLiteralExpr(1, [[lit(1), lit(2)], [lit(3), lit(4)]])),
        n.DeclarationStmt(2, MatrixType(2, 2), "B", n.VariableExpr(2, "A")),
        n.AssignmentStmt(3, n.MatrixAccessExpr(3, "A", lit(1), lit(1)), lit(99)),
        n.PrintStmt(4, [n.MatrixAccessExpr(4, "B", lit(1), lit(1))]),   # B unchanged -> 1.0
        n.PrintStmt(5, [n.MatrixAccessExpr(5, "A", lit(2), lit(1))]),   # 1-based -> 3.0
    ]
    assert run(prog) == "1.0\n3.0\n"

def run(statements):
    code = Generator().generate(n.Program(statements))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(code, {})
    return buf.getvalue()

def test_int_division_truncates_toward_zero():
    seven_neg = n.UnaryExpr(1, n.LiteralExpr(1, 7), "-")
    div = n.BinaryExpr(1, seven_neg, "/", n.LiteralExpr(1, 2))
    assert run([n.PrintStmt(1, [div])]) == "-3\n"

def test_int_division_with_variables():
    prog = [
        n.DeclarationStmt(1, IntType(), "a", n.UnaryExpr(1, n.LiteralExpr(1, 7), "-")),
        n.DeclarationStmt(2, IntType(), "b", n.LiteralExpr(2, 2)),
        n.PrintStmt(3, [n.BinaryExpr(3, n.VariableExpr(3, "a"), "/", n.VariableExpr(3, "b"))]),
    ]
    print(Generator().generate(n.Program(prog)))
    assert run(prog) == "-3\n"

def test_block_shadowing():
    prog = [
        n.DeclarationStmt(1, IntType(), "x", n.LiteralExpr(1, 1)),
        n.BlockStmt(2, [n.DeclarationStmt(2, IntType(), "x", n.LiteralExpr(2, 2))]),
        n.PrintStmt(3, [n.VariableExpr(3, "x")]),
    ]
    assert run(prog) == "1\n"

def test_print_matrix_format():
    lit = lambda v: n.LiteralExpr(1, v)
    prog = [
        n.DeclarationStmt(1, MatrixType(2, 2), "A",
            n.MatrixLiteralExpr(1, [[lit(1), lit(2)], [lit(3), lit(4)]])),
        n.PrintStmt(2, [lit("A ="), n.VariableExpr(2, "A")]),
    ]
    assert run(prog) == "A =\n1.0 2.0\n3.0 4.0\n"

def test_int_literal_in_float_declaration_prints_as_float():
    prog = [
        n.DeclarationStmt(1, FloatType(), "x", n.LiteralExpr(1, 3)),
        n.PrintStmt(2, [n.VariableExpr(2, "x")]),
    ]
    assert run(prog) == "3.0\n"

def test_float_division_by_zero_is_inf():
    div = n.BinaryExpr(1, n.LiteralExpr(1, 1.0), "/", n.LiteralExpr(1, 0.0))
    assert run([n.PrintStmt(1, [div])]) == "inf\n"

def test_while_loop():
    v = lambda name: n.VariableExpr(2, name)
    prog = [
        n.DeclarationStmt(1, IntType(), "k", n.LiteralExpr(1, 3)),
        n.DeclarationStmt(1, IntType(), "total", n.LiteralExpr(1, 0)),
        n.WhileStmt(2, v("k"), n.BlockStmt(2, [
            n.AssignmentStmt(3, "total", n.BinaryExpr(3, v("total"), "+", v("k"))),
            n.AssignmentStmt(4, "k", n.BinaryExpr(4, v("k"), "-", n.LiteralExpr(4, 1))),
        ])),
        n.PrintStmt(5, [v("total")]),
    ]
    assert run(prog) == "6\n"

def test_if_else():
    prog = [
        n.DeclarationStmt(1, IntType(), "c", n.LiteralExpr(1, 0)),
        n.IfStmt(2, n.VariableExpr(2, "c"),
                 n.PrintStmt(3, [n.LiteralExpr(3, "yes")]),
                 n.PrintStmt(4, [n.LiteralExpr(4, "no")])),
    ]
    assert run(prog) == "no\n"

def test_empty_if_body_emits_pass():
    prog = [
        n.IfStmt(1, n.LiteralExpr(1, 1), n.BlockStmt(1, [])),
        n.PrintStmt(2, [n.LiteralExpr(2, "ok")]),
    ]
    assert run(prog) == "ok\n"