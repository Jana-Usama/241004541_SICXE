from errors import AssemblerError
from parser import analyze_operand
from tables import FORMAT1, FORMAT2, FORMAT34, REGISTER_CODES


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



#Returns the literal table key

def literal_key(operand):
    kind = operand[1:2].upper()
    key = "=" + kind + operand[2:]
    if kind == "X":
        key = key.upper()
    return key


#Returns the address of a symbol or literal or raises AssemblerError

def find_target(value, program, line):
    if value.startswith("="):
        key = literal_key(value)
        if key not in program["littab"]:
            raise AssemblerError(f"Undefined literal '{value}'", line)
        return program["littab"][key]["address"]
    key = value.upper()
    if key not in program["symtab"]:
        raise AssemblerError(f"Undefined symbol '{value}'", line)
    return program["symtab"][key]


#Object code of a format 3 or 4 instruction
#base is the current base value or none

def format34_code(record, program, base):
    line = record["line"]
    info = analyze_operand(record["opcode"], record["operand"], line)
    value = info["value"]
    extended = info["extended"]
    opcode = FORMAT34[info["mnemonic"]]

    ni = {"simple": 3, "immediate": 1, "indirect": 2}[info["mode"]]
    x = 8 if info["indexed"] else 0
    e = 1 if extended else 0
    flags = 0          # 4 = base relative and 2 = PC relative
    modify = False

    if value == "":
        disp = 0
    elif value.isdigit():
        disp = int(value)
        if disp > (0xFFFFF if extended else 0xFFF):
            raise AssemblerError("Value is out of range for this instruction format", line)
    else:
        target = find_target(value, program, line)
        if extended:
            disp = target
            modify = True
        else:
            disp = target - (record["loc"] + 3)
            if -2048 <= disp <= 2047:
                flags = 2
                disp &= 0xFFF
            elif base is not None and 0 <= target - base <= 4095:
                flags = 4
                disp = target - base
            else:
                raise AssemblerError(
                    "Address out of range for PC and base relative addressing", line)

    xbpe = x | flags | e
    if extended:
        word = ((opcode | ni) << 24) | (xbpe << 20) | disp
        return to_hex(word, 8), modify
    word = ((opcode | ni) << 16) | (xbpe << 12) | disp
    return to_hex(word, 6), modify