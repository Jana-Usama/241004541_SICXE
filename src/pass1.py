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

#Runs Pass 1. Returns a dictionary with the program name, the start address,
#the location counter and a list of records

def pass1(lines):
    statements = remove_blank_and_comments(lines)
    if not statements:
        raise AssemblerError("Source file has no statements")

    program = {"name": "", "start": 0, "locctr": 0, "records": []}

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
            if length is not None:
                program["locctr"] += length
            elif opcode not in DIRECTIVES:
                raise AssemblerError(f"Invalid operation code '{opcode}'", number)

        if program["locctr"] > MAX_ADDRESS + 1:
            raise AssemblerError("Program exceeds the available memory", number)

        program["records"].append({
            "line": number,
            "loc": location,
            "label": label,
            "opcode": opcode,
            "operand": operand,
        })

    return program