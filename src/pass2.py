from errors import AssemblerError
from tables import FORMAT1, FORMAT2, REGISTER_CODES


#Formats a number as uppercase hex with a fixed number of digits

def to_hex(value, digits):
    return format(value, "0" + str(digits) + "X")


#Returns the register number for a register name or raises AssemblerError

def register_number(name, line):
    key = name.upper()
    if key not in REGISTER_CODES:
        raise AssemblerError(f"Invalid register '{name}'", line)
    return REGISTER_CODES[key]


#Converts a decimal string and checks it is between low and high

def small_number(text, low, high, line):
    if not text.isdigit() or not low <= int(text) <= high:
        raise AssemblerError(f"Number must be between {low} and {high}", line)
    return int(text)


#Object code of a format 1 instruction

def format1_code(mnemonic):
    return to_hex(FORMAT1[mnemonic], 2)


#Object code of a format 2 instruction

def format2_code(mnemonic, operand, line):
    parts = [p.strip() for p in operand.split(",")] if operand else []
    needed = 1 if mnemonic in ("CLEAR", "TIXR", "SVC") else 2
    if len(parts) != needed:
        raise AssemblerError(f"{mnemonic} needs {needed} operand(s)", line)

    if mnemonic in ("CLEAR", "TIXR"):
        r1, r2 = register_number(parts[0], line), 0
    elif mnemonic == "SVC":
        r1, r2 = small_number(parts[0], 0, 15, line), 0
    elif mnemonic in ("SHIFTL", "SHIFTR"):
        r1 = register_number(parts[0], line)
        r2 = small_number(parts[1], 1, 16, line) - 1
    else:
        r1 = register_number(parts[0], line)
        r2 = register_number(parts[1], line)
    return to_hex(FORMAT2[mnemonic], 2) + format(r1, "X") + format(r2, "X")