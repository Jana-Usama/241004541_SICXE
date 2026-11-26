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