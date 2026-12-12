import hashlib
import math
import os
import random
import time

from md5_core import VARIANTS, md5

LIB = "hashlib.md5"


def hashers():
    hs = {name: (lambda m, f=f: md5(m, f)) for name, f in VARIANTS.items()}
    hs[LIB] = lambda m: hashlib.md5(m).digest()
    return hs


def _bits(d: bytes) -> int:
    return int.from_bytes(d, "big")


def flip_bit(msg: bytes, i: int) -> bytes:
    b = bytearray(msg)
    b[i // 8] ^= 1 << (i % 8)
    return bytes(b)


def speed(fn, size: int, n: int) -> float:
    msgs = [os.urandom(size) for _ in range(n)]
    t = time.perf_counter()
    for m in msgs:
        fn(m)
    return n / (time.perf_counter() - t)


def avalanche(fn, samples: int, size: int = 32, seed: int = 1):
    rng = random.Random(seed)
    out = []
    for _ in range(samples):
        m = rng.randbytes(size)
        i = rng.randrange(size * 8)
        out.append((_bits(fn(m)) ^ _bits(fn(flip_bit(m, i)))).bit_count())
    return out


def diffusion_curve(funcs, steps_list, samples: int = 150, seed: int = 1):
    res = []
    for s in steps_list:
        flips = avalanche(lambda m: md5(m, funcs, s), samples, seed=seed)
        res.append(sum(flips) / len(flips) / 128)
    return res


def collision_hunt(fn, bits: int, trial: int = 0, limit: int = 1 << 22):
    seen = {}
    shift = 128 - bits
    for k in range(limit):
        m = b"%d-msg-%d" % (trial, k)
        p = _bits(fn(m)) >> shift
        if p in seen:
            return k + 1, seen[p], m, format(p, "0%dx" % ((bits + 3) // 4))
        seen[p] = m
    return None


def birthday_expected(bits: int) -> float:
    return math.sqrt(math.pi / 2 * 2**bits)
