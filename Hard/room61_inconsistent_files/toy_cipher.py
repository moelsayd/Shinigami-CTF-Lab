#!/usr/bin/env python3
"""Toy 16-byte block cipher + CBC + PKCS#7, standard library only.

It replaces pycryptodome for room61. The point of the room is the padding
oracle, not the strength of the cipher: this is an 8-round Feistel network over
a 16-byte block with a SHA-256 round function, which is invertible, keyed, and
cheap enough to run inside a lab.
"""
import hashlib

BLOCK = 16
KEY = b"filecorp-toy-key-2026"


def _f(key, r, half):
    return hashlib.sha256(key + bytes([r]) + half).digest()[:8]


def enc_block(key, block):
    left, right = block[:8], block[8:]
    for r in range(8):
        left, right = right, bytes(a ^ b for a, b in zip(left, _f(key, r, right)))
    return left + right


def dec_block(key, block):
    left, right = block[:8], block[8:]
    for r in reversed(range(8)):
        left, right = bytes(a ^ b for a, b in zip(right, _f(key, r, left))), left
    return left + right


def pad(data):
    n = BLOCK - len(data) % BLOCK
    return data + bytes([n]) * n


def unpad(data):
    n = data[-1]
    if n < 1 or n > BLOCK or data[-n:] != bytes([n]) * n:
        return None
    return data[:-n]


def cbc_encrypt(key, iv, data):
    out, prev = b"", iv
    data = pad(data)
    for i in range(0, len(data), BLOCK):
        block = bytes(a ^ b for a, b in zip(data[i:i + BLOCK], prev))
        prev = enc_block(key, block)
        out += prev
    return out


def cbc_decrypt(key, iv, ct):
    out, prev = b"", iv
    for i in range(0, len(ct), BLOCK):
        block = ct[i:i + BLOCK]
        out += bytes(a ^ b for a, b in zip(dec_block(key, block), prev))
        prev = block
    return out
