# Checks against the worked example of J. Orlin Grabbe, "The DES Algorithm Illustrated":
# M = 0123456789ABCDEF, K = 133457799BBCDFF1. Run with: python3 test_des.py
from bits import bits_to_hex, hex_to_bits, permute
from des_steps import compute_b, f, halves_until, initial_halves, key_plus, key_schedule, sbox
from tables import IP

IP_INV = [IP.index(j) + 1 for j in range(1, 65)]   # inverse of IP


def clean(s):
    return s.replace(" ", "")


key = hex_to_bits("133457799BBCDFF1")
message = hex_to_bits("0123456789ABCDEF")

kplus = key_plus(key)
assert kplus == clean("1111000 0110011 0010101 0101111 0101010 1011001 1001111 0001111")

halves, keys = key_schedule(kplus)
assert halves[1] == ("1110000110011001010101011111", "1010101011001100111100011110")
assert halves[3] == ("0000110011001010101011111111", "0101011001100111100011110101")
assert keys[0] == clean("000110 110000 001011 101111 111111 000111 000001 110010")
assert keys[1] == clean("011110 011010 111011 011001 110110 111100 100111 100101")
assert keys[2] == clean("010101 011111 110010 001010 010000 101100 111110 011001")
assert keys[15] == clean("110010 110011 110110 001011 000011 100001 011111 110101")

_, l0, r0 = initial_halves(message)
assert l0 == clean("1100 1100 0000 0000 1100 1100 1111 1111")
assert r0 == clean("1111 0000 1010 1010 1111 0000 1010 1010")

# Task 2.6 itself, round 1.
expanded, mixed, blocks = compute_b(keys[0], r0)
assert expanded == clean("011110 100001 010101 010101 011110 100001 010101 010101")
assert mixed == clean("011000 010001 011110 111010 100001 100110 010100 100111")
assert blocks == ["011000", "010001", "011110", "111010", "100001", "100110", "010100", "100111"]

assert sbox(0, "011011") == "0101"
assert "".join(sbox(j, b) for j, b in enumerate(blocks)) == clean("0101 1100 1000 0010 1011 0101 1001 0111")
assert f(r0, keys[0]) == clean("0010 0011 0100 1010 1010 1001 1011 1011")

# The whole cipher: 16 rounds, swap, IP^-1.
l16, r16 = halves_until(l0, r0, keys, 16)[-1]
assert bits_to_hex(permute(r16 + l16, IP_INV)) == "85E813540F0AB405"

print("All checks passed: K+, C/D, K1..K3, K16, L0/R0, E(R0), K1+E(R0), S-boxes, f, C = 85E813540F0AB405")
