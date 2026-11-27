from errors import AssemblerError
from parser import remove_blank_and_comments, split_line

#The largest address in SIC/XE memory

MAX_ADDRESS = 0xFFFFF


#Converts a hexadecimal string to an integer or raises AssemblerError

def parse_hex(text, line_number):
    try:
        return int(text, 16)
    except ValueError:
        raise AssemblerError(f"Invalid hexadecimal number '{text}'", line_number)


#Runs Pass 1. Returns a dictionary with the program name, the start address,
#the location counter and a list of records

def pass1(lines):
    statements = remove_blank_and_comments(lines)
    if not statements:
        raise AssemblerError("Source file has no statements")

    program = {"name": "", "start": 0, "locctr": 0, "records": []}

    for index, (number, text) in enumerate(statements):
        label, opcode, operand = split_line(number, text)

        if opcode == "START":
            if index != 0:
                raise AssemblerError("START must be the first statement", number)
            start = parse_hex(operand, number) if operand else 0
            if start > MAX_ADDRESS:
                raise AssemblerError("Start address is out of range", number)
            program["name"] = label
            program["start"] = start
            program["locctr"] = start

        program["records"].append({
            "line": number,
            "loc": program["locctr"],
            "label": label,
            "opcode": opcode,
            "operand": operand,
        })

    return program