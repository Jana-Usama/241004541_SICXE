# SIC/XE Two-Pass Assembler

This is a command-line two-pass assembler for SIC/XE. I wrote it in Python 3.14 and it only uses the standard library. It takes one assembly file and produces an object program with H, T, M and E records.

## Build and run

There is no build step. Just run:

    python src/main.py <source_file> [output_file]

For example:

    python src/main.py test/actual/example.asm

If it works, the object program is printed and also saved as `<source>.obj` next to the source file (so `test/actual/example.obj` for the example above). You can pass a second argument if you want the output somewhere else. If the source has an error, the assembler prints the message along with the line number, exits with status 1, and does not write any .obj file.

Run file: [src/main.py](src/main.py)

## How the two passes work

Pass 1: First I strip out blank and comment lines, but I keep the original line numbers so error messages still point to the right place. Each remaining line gets split into label, opcode and operand. The location counter then moves forward by the size of each instruction (1, 2, 3 or 4 bytes) or directive. Labels are stored in SYMTAB, and literals go into LITTAB until they get placed at an LTORG or at END. When Pass 1 finishes, it knows the program length and the entry address.

Pass 2: With the tables complete, each statement is encoded. This covers formats 1 to 4 and the n, i, x, b, p, e flags. It tries PC-relative addressing first and falls back to base-relative when BASE is set. After that it handles BYTE, WORD and the literal pool. The object writer then builds the records: H, T (at most 30 bytes each), M (one for every format 4 instruction that uses a symbol) and E. Fields are separated with `^`.

## Data structures

- dict: OPTAB (FORMAT1, FORMAT2, FORMAT34), register codes, SYMTAB, LITTAB
- set: assembler directives
- list of dict: the Pass 1 intermediate records and the Pass 2 output items
- AssemblerError: a single exception class that carries the line number

## Final test samples (test/actual)

| File | What it covers |
|---|---|
| example.asm | The instructor's model-answer example: BASE, +LDB, +JSUB, literals, indexed, indirect, PC- and base-relative, M records |
| formats.asm | Formats 1, 2 and 4, indexed, indirect, RSUB |
| literals.asm | =C'EOF', LTORG, BASE, base-relative addressing, a 4096-byte RESB |
| error.asm | Invalid input. Expected: Error at line 3: Undefined symbol 'MISSING', and no output file is written |

Each of the three valid programs has its generated .obj file sitting next to it.

## Screenshots

![Run 1: example.asm](screenshot/run1.png)

![Run 2: formats.asm](screenshot/run2.png)

![Run 3: literals.asm](screenshot/run3.png)

![Run 4: error.asm](screenshot/run4.png)

## Tests and debugging evidence

    python test/test_parser.py      (21 tests)
    python test/test_pass1.py       (31 tests)
    python test/test_pass2.py       (23 tests)
    python test/test_objwriter.py   (9 tests)
    python test/test_actual.py      (8 tests)

After I finished each test file, I deliberately broke the code (for example the PC-relative offset, the location counter, and the record size limit) to make sure the tests would actually fail. Then I reverted the change.

| Requirement | Where it is tested |

| Comments, blank lines, label/opcode/operand | test_parser.py |
| Location counter, SYMTAB, duplicate labels, literals, program length | test_pass1.py |
| Formats 1 to 4, PC and base relative, out-of-range displacement | test_pass2.py |
| H, T, M, E records, 30-byte limit | test_objwriter.py |
| Whole programs, the project guide's DEMO example and the error case | test_actual.py |

I also tested a few boundary cases. A target more than 2047 bytes away uses base-relative addressing, the same target without BASE is rejected, and an immediate value above 4095 is rejected.

## Key commits

- Pass 1 literals: https://github.com/Jana-Usama/241004541_SICXE/commit/6a3145c
- Pass 1 END and program length: https://github.com/Jana-Usama/241004541_SICXE/commit/aa8f270
- Pass 2 formats 3 and 4: https://github.com/Jana-Usama/241004541_SICXE/commit/b0e47da
- Object writer: https://github.com/Jana-Usama/241004541_SICXE/commit/76f60ab
- Caret-separated records: https://github.com/Jana-Usama/241004541_SICXE/commit/bd236e3