"""Fernet-based encryption for storing user API keys at rest."""
from __future__ import annotations

from cryptography.fernet import Fernet

from robustcard_api.config import settings


def _cipher() -> Fernet:
    key = settings.encryption_key.encode()
    return Fernet(key)


def encrypt(plaintext: str) -> bytes:
    return _cipher().encrypt(plaintext.encode())


def decrypt(ciphertext: bytes) -> str:
    return _cipher().decrypt(ciphertext).decode()
