# Helpers for bit strings. A block is a Python string of '0' and '1',
# bit 1 of the standard is index 0 of the string.

def text_to_bits(text):
    """8 ASCII characters -> 64 bits (8 bits per character)."""
    return "".join(f"{ord(ch):08b}" for ch in text)


def hex_to_bits(value):
    return "".join(f"{int(digit, 16):04b}" for digit in value)


def bits_to_hex(bits):
    return "".join(f"{int(bits[i:i + 4], 2):X}" for i in range(0, len(bits), 4))


def permute(bits, table):
    """Output bit j is input bit table[j - 1] (tables are 1-based)."""
    return "".join(bits[position - 1] for position in table)


def rotate_left(bits, count):
    return bits[count:] + bits[:count]


def xor(a, b):
    return "".join("1" if x != y else "0" for x, y in zip(a, b))


def group(bits, size):
    """'011110100001...' -> '011110 100001 ...' for display."""
    return " ".join(bits[i:i + size] for i in range(0, len(bits), size))
