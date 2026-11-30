from errors import AssemblerError
from parser import analyze_operand
from tables import DIRECTIVES, FORMAT1, FORMAT2, FORMAT34, REGISTER_CODES, lookup_instruction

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
#base is the current BASE value or none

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


#Object code of a constant

def byte_data(operand, line):
    kind = operand[0].upper()
    body = operand[2:-1]
    if kind == "C":
        try:
            return body.encode("ascii").hex().upper()
        except UnicodeEncodeError:
            raise AssemblerError("Character constant must be ASCII", line)
    return body.upper()


#Object code of a WORD directive

def word_data(operand, line):
    try:
        value = int(operand)
    except ValueError:
        raise AssemblerError(f"Invalid WORD operand '{operand}'", line)
    if not -8388608 <= value <= 16777215:
        raise AssemblerError("WORD value is out of range", line)
    return to_hex(value & 0xFFFFFF, 6)


#Encodes a WORD value and knows if it needs relocation

def encode_word(operand, program, line):
    try:
        value = int(operand)
        relocatable = False
    except ValueError:
        value = find_target(operand, program, line)
        relocatable = True

    if not -8388608 <= value <= 16777215:
        raise AssemblerError("WORD value is out of range", line)

    return to_hex(value & 0xFFFFFF, 6), relocatable


#The value given to BASE: a decimal number or a symbol

def base_value(operand, program, line):
    if operand == "":
        raise AssemblerError("Missing operand", line)
    if operand.isdigit():
        return int(operand)
    return find_target(operand, program, line)


#Runs Pass 2

def pass2(program):
    base = None
    items = []
    for record in program["records"]:
        opcode = record["opcode"]
        operand = record["operand"]
        line = record["line"]
        item = {"loc": record["loc"], "code": "", "reserve": False,
        "modify": False, "modifications": [], "line": line}

        if record["label"] == "*":
            item["code"] = byte_data(opcode[1:], line)
        elif opcode == "BASE":
            base = base_value(operand, program, line)
        elif opcode == "NOBASE":
            base = None
        elif opcode in ("RESW", "RESB"):
            item["reserve"] = True
        elif opcode == "WORD":
            item["code"], relocatable = encode_word(operand, program, line)
            if relocatable:
                item["modifications"].append((record["loc"], "06"))
        elif opcode == "BYTE":
            item["code"] = byte_data(operand, line)
        elif opcode in DIRECTIVES:
            pass
        else:
            fmt = lookup_instruction(opcode)[0]
            if fmt == 1:
                item["code"] = format1_code(opcode)
            elif fmt == 2:
                item["code"] = format2_code(opcode, operand, line)
            else:
                item["code"], item["modify"] = format34_code(record, program, base)
                if item["modify"]:
                    item["modifications"].append((record["loc"] + 1, "05"))

        if item["code"] or item["reserve"]:
            items.append(item)
    return items