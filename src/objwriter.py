from pass2 import to_hex

#A text record holds at most 30 bytes which is 60 hex digits

MAX_T_HEX = 60


#H record: program name (6 characters), start address and program length

def header_record(program):
    name = program["name"][:6].ljust(6)
    return "H" + name + to_hex(program["start"], 6) + to_hex(program["length"], 6)


#T records
#Reserved space ends the current record.
#An instruction that does not fit in the current record starts a new one
#Only a constant longer than a whole record is split across records

def text_records(items):
    chunks = []
    current = None
    for item in items:
        if item["reserve"]:
            current = None
            continue
        code = item["code"]
        loc = item["loc"]
        if current is not None and len(current[1]) + len(code) > MAX_T_HEX and len(code) <= MAX_T_HEX:
            current = None
        while code:
            if current is None or len(current[1]) >= MAX_T_HEX:
                current = [loc, ""]
                chunks.append(current)
            room = MAX_T_HEX - len(current[1])
            current[1] += code[:room]
            loc += len(code[:room]) // 2
            code = code[room:]
    return ["T" + to_hex(start, 6) + to_hex(len(code) // 2, 2) + code for start, code in chunks]


#M records: one for every format 4 instruction that uses a symbol

def modification_records(items):
    return ["M" + to_hex(item["loc"] + 1, 6) + "05" for item in items if item["modify"]]


#E record: the address of the first instruction to execute

def end_record(program):
    return "E" + to_hex(program["first"], 6)


#Returns the whole object program as a list of lines

def object_program(program, items):
    return ([header_record(program)] + text_records(items)
            + modification_records(items) + [end_record(program)])