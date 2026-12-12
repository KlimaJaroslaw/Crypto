import math

MASK = 0xFFFFFFFF

S = [7, 12, 17, 22] * 4 + [5, 9, 14, 20] * 4 + [4, 11, 16, 23] * 4 + [6, 10, 15, 21] * 4

K = [int(abs(math.sin(i + 1)) * 2**32) & MASK for i in range(64)]

INIT = (0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476)


def rotl(x, n):
    return ((x << n) | (x >> (32 - n))) & MASK


STANDARD = (
    lambda b, c, d: (b & c) | (~b & d),
    lambda b, c, d: (b & d) | (c & ~d),
    lambda b, c, d: b ^ c ^ d,
    lambda b, c, d: c ^ (b | ~d),
)

CUSTOM = (
    lambda b, c, d: (b & c) | (b & d) | (c & d),
    lambda b, c, d: (c & d) | (~c & b),
    lambda b, c, d: b ^ (c & d),
    lambda b, c, d: b ^ (c | ~d),
)

WEAK = (lambda b, c, d: b ^ c ^ d,) * 4

VARIANTS = {"MD5 (własne)": STANDARD, "MD5 zmodyfikowane": CUSTOM, "MD5 słabe": WEAK}


def pad(msg: bytes) -> bytes:
    bit_len = (len(msg) * 8) & 0xFFFFFFFFFFFFFFFF
    msg += b"\x80"
    msg += b"\x00" * ((56 - len(msg) % 64) % 64)
    return msg + bit_len.to_bytes(8, "little")


def md5(msg: bytes, funcs=STANDARD, steps: int = 64) -> bytes:
    a0, b0, c0, d0 = INIT
    data = pad(msg)
    for off in range(0, len(data), 64):
        M = [int.from_bytes(data[off + 4 * j: off + 4 * j + 4], "little") for j in range(16)]
        a, b, c, d = a0, b0, c0, d0
        for i in range(steps):
            r = i >> 4
            f = funcs[r](b, c, d) & MASK
            g = (i, 5 * i + 1, 3 * i + 5, 7 * i)[r] % 16
            f = (f + a + K[i] + M[g]) & MASK
            a, d, c = d, c, b
            b = (b + rotl(f, S[i])) & MASK
        a0 = (a0 + a) & MASK
        b0 = (b0 + b) & MASK
        c0 = (c0 + c) & MASK
        d0 = (d0 + d) & MASK
    return b"".join(x.to_bytes(4, "little") for x in (a0, b0, c0, d0))


def md5_hex(msg: bytes, funcs=STANDARD) -> str:
    return md5(msg, funcs).hex()
