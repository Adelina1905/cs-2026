"""MD6 hash function (Rivest et al., 2008), standard mode: no key, L = 64, r = 40 + d/4.

The Wolfram Language has no built-in MD6 (Hash[] supports MD2/MD4/MD5, SHA-*, SHA3-*,
RIPEMD-160, ...), so the MD6-256 (task 2) and MD6-128 (task 3) digests used in
laboratory work no. 6 are computed with this module and then pasted into Wolfram
as decimal numbers.

The message m is the plaintext decrypted in laboratory work no. 2, stored in
message_lab2.txt (one line, no final newline) and hashed as UTF-8 bytes.

Usage:  python3 md6.py message_lab2.txt
"""
import sys

W = 64                       # word size in bits
MASK = (1 << W) - 1
N = 89                       # words in the input of the compression function
C = 16                       # words in the output (chunk) of the compression function
B = 64                       # words in a message block (512 bytes)

# Q: the first 960 bits of the fractional part of sqrt(6)
Q = [
    0x7311c2812425cfa0, 0x6432286434aac8e7, 0xb60450e9ef68b7c1,
    0xe8fb23908d9f06f1, 0xdd2e76cba691e5bf, 0x0cd0d63b2c30bc41,
    0x1f8ccf6823058f8a, 0x54e5ed5b88e3775d, 0x4ad12aae0a6d6031,
    0x3e7f16bb88222e0d, 0x8af8671d3fb50c2c, 0x995ad1178bd25c31,
    0xc878c1dd04c4b633, 0x3b72066c7a1552ac, 0x0d6f3522631effcb,
]
T0, T1, T2, T3, T4 = 17, 18, 21, 31, 67           # tap positions (t5 = n = 89)
R_SHIFT = [10, 5, 13, 10, 11, 12, 2, 7, 14, 15, 7, 13, 11, 7, 6, 12]
L_SHIFT = [11, 24, 9, 16, 15, 9, 27, 15, 6, 2, 29, 8, 15, 5, 31, 9]
S0 = 0x0123456789abcdef
SMASK = 0x7311c2812425cfa0


def compress(words, rounds):
    """MD6 compression function f: 89 input words -> 16 output words."""
    a = list(words)
    s = S0
    for i in range(N, N + 16 * rounds):
        step = (i - N) % 16
        x = s ^ a[i - N] ^ a[i - T0]
        x ^= (a[i - T1] & a[i - T2]) ^ (a[i - T3] & a[i - T4])
        x ^= x >> R_SHIFT[step]
        a.append(x ^ ((x << L_SHIFT[step]) & MASK))
        if step == 15:                               # new round constant
            s = (((s << 1) | (s >> 63)) & MASK) ^ (s & SMASK)
    return a[-C:]


def control_word(rounds, mode_l, z, p, keylen, d):
    """V = 0^4 | r (12) | L (8) | z (4) | p (16) | keylen (8) | d (12)."""
    return ((rounds << 48) | (mode_l << 40) | (z << 36) |
            (p << 20) | (keylen << 12) | d)


def md6(message: bytes, d: int = 256, rounds: int | None = None, mode_l: int = 64) -> bytes:
    """Return the d-bit MD6 digest of message (PAR mode, 4-ary tree)."""
    if rounds is None:
        rounds = 40 + d // 4
    key = [0] * 8
    level = 0
    data = message
    while True:
        level += 1
        blocks = max(1, -(-len(data) // (8 * B)))   # blocks of 512 bytes
        z = 1 if blocks == 1 else 0                  # final compression?
        out = b""
        for idx in range(blocks):
            chunk = data[idx * 8 * B:(idx + 1) * 8 * B]
            p = (8 * B - len(chunk)) * 8             # padding bits
            chunk = chunk + bytes(8 * B - len(chunk))
            blk = [int.from_bytes(chunk[8 * j:8 * j + 8], "big") for j in range(B)]
            u = (level << 56) | idx
            v = control_word(rounds, mode_l, z, p, 0, d)
            res = compress(Q + key + [u, v] + blk, rounds)
            out += b"".join(w.to_bytes(8, "big") for w in res)
        if z:
            return out[-d // 8:]
        data = out


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "message_lab2.txt"
    with open(path, encoding="utf-8") as f:
        data = f.read().encode("utf-8")
    print(f"message: {len(data)} bytes = {len(data) * 8} bits")
    for bits in (256, 128):
        h = md6(data, bits)
        print(f"MD6-{bits} = {h.hex()}")
        print(f"  decimal = {int.from_bytes(h, 'big')}")
