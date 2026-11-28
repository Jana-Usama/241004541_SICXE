import os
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


# The default output file: same name and folder as the source, with the .obj extension.
def output_path(source_path):
    return os.path.splitext(source_path)[0] + ".obj"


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

    out = sys.argv[2] if len(sys.argv) == 3 else output_path(path)
    with open(out, "w") as f:
        f.write("\n".join(records) + "\n")
    print(f"Object program written to {out}")


if __name__ == "__main__":
    main()