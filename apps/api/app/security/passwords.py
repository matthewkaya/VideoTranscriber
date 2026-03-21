from __future__ import annotations

import hashlib
import hmac
import os

SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_KEY_LEN = 64


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_KEY_LEN,
    )
    return "scrypt${}${}${}${}${}".format(
        SCRYPT_N,
        SCRYPT_R,
        SCRYPT_P,
        salt.hex(),
        derived.hex(),
    )


def verify_password(password: str, password_hash: str) -> bool:
    algorithm, n_value, r_value, p_value, salt_hex, expected_hex = password_hash.split("$", 5)
    if algorithm != "scrypt":
        raise ValueError("Unsupported password algorithm.")
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=bytes.fromhex(salt_hex),
        n=int(n_value),
        r=int(r_value),
        p=int(p_value),
        dklen=len(bytes.fromhex(expected_hex)),
    )
    return hmac.compare_digest(derived.hex(), expected_hex)
