import sys

from errors import AssemblerError
from objwriter import object_program
from pass1 import pass1
from pass2 import pass2


#Reads an assembly file and returns its lines

def read_source(path):
    with open(path, "r") as f:
        return [line.rstrip("\n") for line in f]


#Runs both passes and returns the object program

def assemble(lines):
    program = pass1(lines)
    items = pass2(program)
    return object_program(program, items)


def main():
    print("SIC/XE Two-Pass Assembler")

    if len(sys.argv) not in (2, 3):
        print("Usage: python src/main.py <source_file> [output_file]")
        sys.exit(1)

    path = sys.argv[1]
    try:
        lines = read_source(path)
    except FileNotFoundError:
        print(f"Error: file '{path}' not found")
        sys.exit(1)

    try:
        records = assemble(lines)
    except AssemblerError as error:
        print(error)
        sys.exit(1)

    print("Object program:")
    for record in records:
        print(record)

    if len(sys.argv) == 3:
        with open(sys.argv[2], "w") as f:
            f.write("\n".join(records) + "\n")
        print(f"Object program written to {sys.argv[2]}")


if __name__ == "__main__":
    main()