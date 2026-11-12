import secrets

from bits import bits_to_hex, group, text_to_bits
from des_steps import compute_b, halves_until, initial_halves, key_plus, key_schedule
from tables import E, IP, PC1, PC2, SHIFTS
from validation import InputError, prepare_bits, prepare_block_text, prepare_round


def ask(prompt, parser):
    """Ask again and again until the parser accepts the value."""
    while True:
        try:
            return parser(input(prompt))
        except InputError as error:
            print("  Error: " + str(error).replace("\n", "\n         "))


def ask_choice(prompt, choices):
    while True:
        value = input(prompt).strip()
        if value in choices:
            return value
        print(f"  Error: choose one of: {', '.join(choices)}.")


def title(text):
    print()
    print(f"--- {text} " + "-" * max(0, 66 - len(text)))


def show_table(name, table, width):
    print(f"Table {name}:")
    for i in range(0, len(table), width):
        print("    " + " ".join(f"{x:>2}" for x in table[i:i + width]))


# ---- Task 2.6 ----------------------------------------------------------------

def solve(i, k, r):
    """Print every step of B1...B8 = Ki + E(R(i-1)) for round i."""
    title(f"Task 2.6 - round {i}: B1B2...B8 = K{i} + E(R{i - 1})")
    print(f"K{i}     = {group(k, 6)}   (hex {bits_to_hex(k)})")
    print(f"R{i - 1:<6}= {group(r, 4)}   (hex {bits_to_hex(r)})")
    print()
    show_table("E (expansion, 32 -> 48 bits)", E, 6)

    expanded, mixed, blocks = compute_b(k, r)

    title(f"Step 1. Expansion E(R{i - 1})")
    print("Output block j takes bits E[6j-5 .. 6j] of R:")
    for j in range(8):
        positions = E[6 * j:6 * j + 6]
        sources = " ".join(f"{p:>2}" for p in positions)
        values = " ".join(f"{r[p - 1]:>2}" for p in positions)
        print(f"  block {j + 1}: bits {sources}  ->  {values}  =  {expanded[6 * j:6 * j + 6]}")
    print(f"R{i - 1}".ljust(10) + f"= {group(r, 4)}")
    print(f"E(R{i - 1})".ljust(10) + f"= {group(expanded, 6)}")

    title(f"Step 2. XOR with the round key K{i}")
    print(f"K{i}".ljust(15) + f"= {group(k, 6)}")
    print(f"E(R{i - 1})".ljust(15) + f"= {group(expanded, 6)}")
    print(" " * 17 + "-" * 55)
    print(f"K{i} + E(R{i - 1})".ljust(15) + f"= {group(mixed, 6)}")

    title("Step 3. Split into eight 6-bit blocks")
    for j, b in enumerate(blocks, start=1):
        row, column = int(b[0] + b[5], 2), int(b[1:5], 2)
        print(f"  B{j} = {b}   -> input of S{j} (row {b[0]}{b[5]} = {row}, column {b[1:5]} = {column:>2})")

    title("Result")
    print(f"B1B2B3B4B5B6B7B8 = {' '.join(blocks)}")
    print(f"                 = {bits_to_hex(mixed)} (hex)")


# ---- Ways to obtain the input -------------------------------------------------

def manual_input():
    i = ask("Round number i (1-16): ", prepare_round)
    k = ask(f"K{i} (48 bits or 12 hex digits): ", lambda s: prepare_bits(s, 48))
    r = ask(f"R{i - 1} (32 bits or 8 hex digits): ", lambda s: prepare_bits(s, 32))
    solve(i, k, r)


def random_input():
    i = secrets.randbelow(16) + 1
    k = format(secrets.randbits(48), "048b")
    r = format(secrets.randbits(32), "032b")
    print(f"Generated: i = {i}, K{i} = {bits_to_hex(k)}, R{i - 1} = {bits_to_hex(r)}")
    solve(i, k, r)


def derived_input():
    """Compute Ki and R(i-1) from a real key and message, showing the whole path."""
    key = ask("Key (8 characters): ", prepare_block_text)
    message = ask("Message block (8 characters): ", prepare_block_text)
    i = ask("Round number i (1-16): ", prepare_round)

    title(f"Key schedule up to K{i}")
    key_bits = text_to_bits(key)
    print(f"K  = '{key}' = {bits_to_hex(key_bits)} (hex)")
    print(f"   = {group(key_bits, 8)}")
    show_table("PC-1 (64 -> 56 bits)", PC1, 7)
    kplus = key_plus(key_bits)
    print(f"K+ = {group(kplus, 7)}")
    halves, keys = key_schedule(kplus)
    print(f"Shift schedule: {SHIFTS}")
    for n in range(i + 1):
        c, d = halves[n]
        shift = f"(<< {SHIFTS[n - 1]})" if n else "      "
        print(f"  C{n:<2} = {c}   D{n:<2} = {d}  {shift}")
    show_table("PC-2 (56 -> 48 bits)", PC2, 6)
    c, d = halves[i]
    print(f"C{i}D{i} = {group(c + d, 7)}")
    print(f"K{i}   = {group(keys[i - 1], 6)}")

    title("Message: IP, L0 and R0" if i == 1 else f"Message: IP and rounds 1 .. {i - 1}")
    message_bits = text_to_bits(message)
    print(f"M  = '{message}' = {bits_to_hex(message_bits)} (hex)")
    print(f"   = {group(message_bits, 8)}")
    show_table("IP (initial permutation)", IP, 8)
    permuted, l0, r0 = initial_halves(message_bits)
    print(f"IP = {group(permuted, 4)}")
    pairs = halves_until(l0, r0, keys, i - 1)
    for n, (l, r) in enumerate(pairs):
        print(f"  L{n:<2} = {group(l, 4)}   R{n:<2} = {group(r, 4)}")

    solve(i, keys[i - 1], pairs[-1][1])


def main():
    print("=== DES, Task 2.6: B1B2...B8 = Ki + E(R(i-1)) ===")
    while True:
        print()
        print("1. Enter Ki and R(i-1)")
        print("2. Generate Ki and R(i-1) randomly")
        print("3. Compute Ki and R(i-1) from a key and a message (8 characters each)")
        print("0. Exit")
        choice = ask_choice("Choose: ", ["1", "2", "3", "0"])
        if choice == "0":
            print("Bye!")
            break
        {"1": manual_input, "2": random_input, "3": derived_input}[choice]()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
