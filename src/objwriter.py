from pass2 import to_hex

#A text record holds at most 30 bytes which is 60 hex digits

MAX_T_HEX = 60

#The fields of every record are separated by this character

SEP = "^"


#H record: program name (6 characters), start address and program length

def header_record(program):
    name = program["name"][:6].ljust(6)
    return SEP.join(["H", name, to_hex(program["start"], 6), to_hex(program["length"], 6)])


#T records
#Reserved space ends the current record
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
        if current is not None and current[2] + len(code) > MAX_T_HEX and len(code) <= MAX_T_HEX:
            current = None
        while code:
            if current is None or current[2] >= MAX_T_HEX:
                current = [loc, [], 0]
                chunks.append(current)
            room = MAX_T_HEX - current[2]
            piece = code[:room]
            current[1].append(piece)
            current[2] += len(piece)
            loc += len(piece) // 2
            code = code[room:]
    return [SEP.join(["T", to_hex(start, 6), to_hex(size // 2, 2)] + pieces)
            for start, pieces, size in chunks]


#M records for relocatable fields

def modification_records(items):
    records = []

    for item in items:
        for location, length in item.get("modifications", []):
            records.append(
                SEP.join(["M", to_hex(location, 6), length])
            )

    return records


#E record: the address of the first instruction to execute

def end_record(program):
    return SEP.join(["E", to_hex(program["first"], 6)])


#Returns the whole object program as a list of lines

def object_program(program, items):
    return (
        [header_record(program)]
        + text_records(items)
        + modification_records(items)
        + [end_record(program)]
    )