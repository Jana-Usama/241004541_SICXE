from errors import AssemblerError
from tables import FORMAT1, FORMAT34

# Returns True for blank lines and for comment lines

def is_blank_or_comment(line):
    stripped = line.strip()
    return stripped == "" or stripped.startswith(".")


def remove_blank_and_comments(lines):
    result = []
    for number, line in enumerate(lines, start=1):
        if not is_blank_or_comment(line):
            result.append((number, line))
    return result

# Mnemonics that never have an operand, so any text after them is a comment.
NO_OPERAND = set(FORMAT1) | {"RSUB", "NOBASE", "LTORG"}


# Reads the operand from the text that follows the opcode.
# Constants like C'EOF HI' or X'F1' may contain spaces, so they end at the closing quote.
def extract_operand(remainder, line_number):
    check = remainder[1:] if remainder.startswith("=") else remainder
    if check[:2].upper() in ("C'", "X'"):
        end = remainder.find("'", remainder.find("'") + 1)
        if end == -1:
            raise AssemblerError("Unterminated constant in operand", line_number)
        return remainder[:end + 1]
    return remainder.split()[0]


# Splits one source line into (label, opcode, operand)
# label is "" when the line starts with a space. operand is "" when there is none

def split_line(line_number, text):
    text = text.rstrip()
    label = ""
    if not text[0].isspace():
        parts = text.split(None, 1)
        label = parts[0]
        rest = parts[1] if len(parts) > 1 else ""
    else:
        rest = text
    rest = rest.strip()
    if rest == "":
        raise AssemblerError("Missing opcode", line_number)

    parts = rest.split(None, 1)
    opcode = parts[0].upper()
    remainder = parts[1].strip() if len(parts) > 1 else ""

    operand = ""
    if opcode not in NO_OPERAND and remainder:
        operand = extract_operand(remainder, line_number)
    return (label, opcode, operand)


# Works out the addressing details of an instruction from its opcode and operand
# Returns a dictionary with: mnemonic, extended (format 4),
# mode, indexed, value
# Only format 3/4 instructions are analysed; format 1/2 operands are left as written
def analyze_operand(opcode, operand, line_number):
    extended = opcode.startswith("+")
    mnemonic = opcode[1:] if extended else opcode
    result = {
        "mnemonic": mnemonic,
        "extended": extended,
        "mode": "simple",
        "indexed": False,
        "value": operand,
    }

    if extended and mnemonic not in FORMAT34:
        raise AssemblerError("Only format 3/4 instructions can use the + prefix", line_number)
    if mnemonic not in FORMAT34:
        return result

    value = operand
    if value.upper().endswith(",X"):
        result["indexed"] = True
        value = value[:-2]

    if value.startswith("#"):
        result["mode"] = "immediate"
        value = value[1:]
    elif value.startswith("@"):
        result["mode"] = "indirect"
        value = value[1:]

    if result["indexed"] and result["mode"] != "simple":
        raise AssemblerError("Indexed addressing cannot be combined with # or @", line_number)
    if value == "" and mnemonic != "RSUB":
        raise AssemblerError("Missing operand", line_number)

    result["value"] = value
    return result