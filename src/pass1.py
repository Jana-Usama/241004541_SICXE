from errors import AssemblerError
from parser import remove_blank_and_comments, split_line
from tables import DIRECTIVES, lookup_instruction

#The largest address in SIC/XE memory

MAX_ADDRESS = 0xFFFFF


#Converts a hexadecimal string to an integer or raises AssemblerError

def parse_hex(text, line_number):
    try:
        return int(text, 16)
    except ValueError:
        raise AssemblerError(f"Invalid hexadecimal number '{text}'", line_number)


#Returns the length in bytes of an instruction or None if the
#opcode is not an instruction
def instruction_length(opcode):
    info = lookup_instruction(opcode)
    if info is None:
        return None
    return info[0]


#Converts a decimal string to a non-negative integer or raises AssemblerError

def parse_decimal(text, line_number):
    try:
        value = int(text)
    except ValueError:
        raise AssemblerError(f"Invalid number '{text}'", line_number)
    if value < 0:
        raise AssemblerError("Number cannot be negative", line_number)
    return value


#Returns the length in bytes of a BYTE operand

def byte_length(operand, line_number):
    if len(operand) >= 4 and operand[1] == "'" and operand.endswith("'"):
        kind = operand[0].upper()
        body = operand[2:-1]
        if kind == "C":
            return len(body)
        if kind == "X":
            if len(body) % 2 != 0:
                raise AssemblerError("Hex constant must have an even number of digits", line_number)
            parse_hex(body, line_number)
            return len(body) // 2
    raise AssemblerError(f"Invalid BYTE operand '{operand}'", line_number)


#Returns the number of bytes a directive takes in memory
#Directives that reserve nothing return 0

def directive_length(opcode, operand, line_number):
    if opcode in ("WORD", "RESW", "RESB", "BYTE") and operand == "":
        raise AssemblerError("Missing operand", line_number)
    if opcode == "WORD":
        return 3
    if opcode == "RESW":
        return 3 * parse_decimal(operand, line_number)
    if opcode == "RESB":
        return parse_decimal(operand, line_number)
    if opcode == "BYTE":
        return byte_length(operand, line_number)
    return 0


#A label must start with a letter and contain only letters or digits or underscores

def is_valid_label(label):
    return label[0].isalpha() and label.replace("_", "a").isalnum()


#Runs Pass 1. Returns a dictionary with the program name, the start address,
#the location counter and a list of records

def pass1(lines):
    statements = remove_blank_and_comments(lines)
    if not statements:
        raise AssemblerError("Source file has no statements")

    program = {"name": "", "start": 0, "locctr": 0, "records": [], "symtab": {}}

    for index, (number, text) in enumerate(statements):
        label, opcode, operand = split_line(number, text)
        location = program["locctr"]

        if opcode == "START":
            if index != 0:
                raise AssemblerError("START must be the first statement", number)
            start = parse_hex(operand, number) if operand else 0
            if start > MAX_ADDRESS:
                raise AssemblerError("Start address is out of range", number)
            program["name"] = label
            program["start"] = start
            program["locctr"] = start
            location = start
        elif opcode == "END":
            pass
        else:
            length = instruction_length(opcode)
            if length is None and opcode in DIRECTIVES:
                length = directive_length(opcode, operand, number)
            if length is None:
                raise AssemblerError(f"Invalid operation code '{opcode}'", number)
            program["locctr"] += length

        if program["locctr"] > MAX_ADDRESS + 1:
            raise AssemblerError("Program exceeds the available memory", number)

        if label and opcode != "START":
            if not is_valid_label(label):
                raise AssemblerError(f"Invalid label '{label}'", number)
            key = label.upper()
            if key in program["symtab"]:
                raise AssemblerError(f"Duplicate label '{label}'", number)
            program["symtab"][key] = location

        program["records"].append({
            "line": number,
            "loc": location,
            "label": label,
            "opcode": opcode,
            "operand": operand,
        })

    return program