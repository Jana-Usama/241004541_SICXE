import sys


def read_source(path):
    """Read an assembly file and return its lines without newline characters."""
    with open(path, "r") as f:
        return [line.rstrip("\n") for line in f]


def main():
    print("SIC/XE Two-Pass Assembler")

    if len(sys.argv) != 2:
        print("Usage: python src/main.py <source_file>")
        sys.exit(1)

    path = sys.argv[1]
    try:
        lines = read_source(path)
    except FileNotFoundError:
        print(f"Error: file '{path}' not found")
        sys.exit(1)

    print(f"Read {len(lines)} lines from {path}")
    for line in lines:
        print(line)


if __name__ == "__main__":
    main()