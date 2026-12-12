import hashlib
import os

from md5_core import CUSTOM, md5_hex

RFC = {
    b"": "d41d8cd98f00b204e9800998ecf8427e",
    b"a": "0cc175b9c0f1b6a831c399e269772661",
    b"abc": "900150983cd24fb0d6963f7d28e17f72",
    b"message digest": "f96b697d7cb7938d525a2f31aaf161d0",
    b"abcdefghijklmnopqrstuvwxyz": "c3fcd3d76192e4007dfb496cca67e13b",
    b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789":
        "d174ab98d277d9f5a5611c2c9f419d9f",
    b"1234567890" * 8: "57edf4a22be3c955ac49da2e2107b67a",
}


def test_rfc_vectors():
    for msg, want in RFC.items():
        assert md5_hex(msg) == want, msg


def test_random_vs_hashlib():
    for n in list(range(0, 130)) + [1000, 4096]:
        m = os.urandom(n)
        assert md5_hex(m) == hashlib.md5(m).hexdigest(), n


def test_custom_differs():
    assert md5_hex(b"abc", CUSTOM) != md5_hex(b"abc")


if __name__ == "__main__":
    test_rfc_vectors(); test_random_vs_hashlib(); test_custom_differs()
    print("all tests passed")
