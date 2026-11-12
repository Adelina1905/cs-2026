class InputError(ValueError):
    pass


def prepare_bits(text, length):
    """Accept `length` binary digits or `length / 4` hex digits (spaces ignored)."""
    value = "".join(text.split())
    if value.lower().startswith("0x"):
        value = value[2:]
    if not value:
        raise InputError("the value is empty.")
    if set(value) <= {"0", "1"} and len(value) == length:
        return value
    hex_digits = length // 4
    # Only 0/1 digits written in groups ("1111 0000") are always meant as binary.
    grouped_binary = set(value) <= {"0", "1"} and len(text.split()) > 1
    if not grouped_binary and all(ch in "0123456789abcdefABCDEF" for ch in value) and len(value) == hex_digits:
        return "".join(f"{int(ch, 16):04b}" for ch in value)
    if set(value) <= {"0", "1"}:
        raise InputError(f"{len(value)} bits were entered, exactly {length} are needed.")
    raise InputError(
        f"enter {length} binary digits (0/1) or {hex_digits} hex digits (0-9, A-F);\n"
        f"'{value}' has {len(value)} characters."
    )


def prepare_round(text):
    value = text.strip()
    if not value.isdigit() or not 1 <= int(value) <= 16:
        raise InputError("the round number must be an integer from 1 to 16.")
    return int(value)


def prepare_block_text(text):
    """A key or a message block: exactly 8 ASCII characters (8 x 8 = 64 bits)."""
    if len(text) != 8:
        raise InputError(f"exactly 8 characters are needed, {len(text)} were entered.")
    bad = [ch for ch in text if not 32 <= ord(ch) <= 126]
    if bad:
        raise InputError(
            f"only printable ASCII characters (codes 32-126) are allowed: {''.join(bad)!r}."
        )
    return text
