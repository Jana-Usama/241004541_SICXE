# SIC/XE Two-Pass Assembler

This is a command-line SIC/XE two-pass assembler that I developed using Python 3.14. It uses only Python's standard library. You can give it an assembly source file, and it will generate an object program containing H, T, M and E records.

## Build and run

There is no build or installation step. Just open the terminal in the project folder and run:

python src/main.py <source_file> [output_file]


For example:

python src/main.py test/actual/example.asm

If the assembly succeeds, the object program will be displayed in the terminal and saved as a `.obj` file next to the source file. For the example above, the output will be saved as `test/actual/example.obj`.

You can also provide a second argument to choose a different output path.

If the source file contains an error, the assembler displays an error message with the corresponding line number, exits with status 1, and does not create an output file.

Run file: [src/main.py](src/main.py)

## How the two passes work

Pass 1: The first pass removes blank lines and comments while keeping the original line numbers for error reporting. It then separates each statement into its label, opcode and operand. The location counter is updated based on the size of each instruction or directive. Labels are stored in SYMTAB, while literals are collected in LITTAB and assigned addresses at LTORG or END. At the end of this pass, the assembler has the program length and entry address.

Pass 2: The second pass uses the tables created in Pass 1 to generate the machine code. It handles instruction formats 1 to 4, including the n, i, x, b, p and e flags. It tries PC-relative addressing first and uses base-relative addressing when BASE is available and needed. It also handles BYTE, WORD and literals.

For relocation, numeric WORD values are treated as absolute and do not generate modification records. WORD values that refer to symbols generate six-half-byte modification records, while format 4 instructions that use symbols generate five-half-byte records.

Finally, the object writer creates the H, T, M and E records. It also manages the text record buffer, keeping each text record within the 30-byte limit and starting a new one when necessary. The fields in the records are separated by `^`.

## Data structures

- Dictionaries: Used for OPTAB (FORMAT1, FORMAT2 and FORMAT34), register codes, SYMTAB and LITTAB.
- Set: Used to store assembler directives.
- Lists of dictionaries: Used for the intermediate records from Pass 1 and the output items from Pass 2.
- AssemblerError: A custom exception that stores the line number of an error.

## Final test samples (`test/actual`)

| File | What it covers |
|---|---|
| example.asm | The instructor's model-answer example, including BASE, +LDB, +JSUB, literals, indexed and indirect addressing, PC-relative and base-relative addressing, and modification records. |
| formats.asm | Instruction formats 1, 2 and 4, indexed and indirect addressing, and RSUB. |
| literals.asm | =C'EOF', LTORG, BASE, base-relative addressing, and a 4096-byte RESB. |
| error.asm | An invalid input example. Expected result: `Error at line 3: Undefined symbol 'MISSING'`, with no output file created. |

The three valid examples also have their generated `.obj` files saved next to their source files.

## Screenshots

![Run 1: example.asm](screenshot/run1.png)

![Run 2: formats.asm](screenshot/run2.png)

![Run 3: literals.asm](screenshot/run3.png)

![Run 4: error.asm](screenshot/run4.png)

## Tests and debugging

I wrote tests for the different parts of the assembler and ended up with 99 tests across six test files.

You can run each test file directly from the project folder:

python test/test_parser.py
python test/test_pass1.py
python test/test_pass2.py
python test/test_objwriter.py
python test/test_actual.py
python test/test_word_relocation.py

Here is how the tests are divided:

| Test file | Number of tests |
|---|---:|
| test_parser.py | 21 |
| test_pass1.py | 31 |
| test_pass2.py | 23 |
| test_objwriter.py | 9 |
| test_actual.py | 8 |
| test_word_relocation.py | 7 |
| Total | 99 |

While testing, I also tried deliberately breaking parts of the code, such as the PC-relative offset calculation, the location counter and the text record size limit. This helped me check that the tests would actually catch errors. I reverted those changes after testing.

The tests cover the following requirements:

| Requirement | Test file |
|---|---|
| Comments, blank lines, and splitting labels, opcodes and operands | test_parser.py |
| Location counter, SYMTAB, duplicate labels, literals and program length | test_pass1.py |
| Formats 1 to 4, PC-relative and base-relative addressing, and displacement limits | test_pass2.py |
| H, T, M and E records, the 30-byte limit and text record buffer | test_objwriter.py |
| Complete sample programs, the project guide's DEMO example and error handling | test_actual.py |
| WORD relocation, absolute WORD values, forward references, modification record lengths and invalid values | test_word_relocation.py |

I also checked some boundary cases. For example, a target more than 2047 bytes away uses base-relative addressing when BASE is set. Without BASE, the assembler rejects it. An immediate value greater than 4095 is also rejected.

## Key commits

- Pass 1 literals: https://github.com/Jana-Usama/241004541_SICXE/commit/6a3145c
- Pass 1 END and program length: https://github.com/Jana-Usama/241004541_SICXE/commit/aa8f270
- Pass 2 formats 3 and 4: https://github.com/Jana-Usama/241004541_SICXE/commit/b0e47da
- Object writer: https://github.com/Jana-Usama/241004541_SICXE/commit/76f60ab
- Caret-separated records: https://github.com/Jana-Usama/241004541_SICXE/commit/bd236e3