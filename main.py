import sys
import os

from src.lexer.lexer import lexer
from src.parser.parser import Parser
from src.semantic.type_checker import check_program
from src.generator.generator import Generator


def compile_file(input_path, output_path=None):
    if not (input_path.endswith(".mat")):
        raise ValueError("Input file must have a .mat extension.")

    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input file not found: {input_path}")

    with open(input_path, "r", encoding="utf-8") as file:
        source = file.read()

    tokens = lexer(source)

    parser = Parser(tokens)
    program = parser.parse_program()

    check_program(program)

    generator = Generator()
    python_code = generator.generate(program)

    compile(python_code, input_path, "exec")

    if output_path is None:
        output_path = os.path.splitext(input_path)[0] + ".py"

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(python_code)

    print(f"Compilation successful!")
    print(f"Generated: {output_path}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <input.mat or input.txt> [output.py]")
        sys.exit(1)

    input_path = sys.argv[1]

    output_path = None
    if len(sys.argv) >= 3:
        output_path = sys.argv[2]

    try:
        compile_file(input_path, output_path)

    except Exception as error:
        print(f"Compilation failed: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
