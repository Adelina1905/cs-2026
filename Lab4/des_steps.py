from bits import permute, rotate_left, xor
from tables import E, IP, P, PC1, PC2, SBOX, SHIFTS


# ---- Task 2.6: B1B2...B8 = Ki XOR E(R(i-1)) ----------------------------------

def expand(r):
    """E: 32-bit R(i-1) -> 48 bits (16 bits are used twice)."""
    return permute(r, E)


def compute_b(k, r):
    """Return E(R(i-1)), Ki + E(R(i-1)) and the list of blocks B1 ... B8."""
    expanded = expand(r)
    mixed = xor(k, expanded)
    blocks = [mixed[i:i + 6] for i in range(0, 48, 6)]
    return expanded, mixed, blocks


# ---- Key schedule (used to obtain Ki from a real key) -----------------------

def key_plus(key_bits):
    """PC-1: 64-bit key -> 56-bit K+."""
    return permute(key_bits, PC1)


def key_schedule(kplus):
    """Return the pairs (C0, D0) ... (C16, D16) and the round keys K1 ... K16."""
    c, d = kplus[:28], kplus[28:]
    halves = [(c, d)]
    keys = []
    for shift in SHIFTS:
        c, d = rotate_left(c, shift), rotate_left(d, shift)
        halves.append((c, d))
        keys.append(permute(c + d, PC2))
    return halves, keys


# ---- Rounds (used to obtain R(i-1) from a real message) ---------------------

def sbox(index, block):
    """Si(Bi): outer bits -> row, middle 4 bits -> column."""
    row = int(block[0] + block[5], 2)
    column = int(block[1:5], 2)
    return f"{SBOX[index][row][column]:04b}"


def f(r, k):
    """The round function f(R, K) = P(S1(B1) ... S8(B8))."""
    _, _, blocks = compute_b(k, r)
    return permute("".join(sbox(i, b) for i, b in enumerate(blocks)), P)


def initial_halves(message_bits):
    """IP on the 64-bit message, then split into L0 and R0."""
    permuted = permute(message_bits, IP)
    return permuted, permuted[:32], permuted[32:]


def halves_until(l0, r0, keys, last):
    """Return [(L0, R0), (L1, R1), ..., (L_last, R_last)].

    Ln = R(n-1), Rn = L(n-1) + f(R(n-1), Kn).
    """
    pairs = [(l0, r0)]
    l, r = l0, r0
    for n in range(last):
        l, r = r, xor(l, f(r, keys[n]))
        pairs.append((l, r))
    return pairs
