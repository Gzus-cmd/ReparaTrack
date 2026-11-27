"""Cifrado de expedientes con AES-256-GCM y derivación de clave Argon2id.

El módulo es puro: no importa FastAPI ni SQLAlchemy, de modo que se puede probar
sin base de datos y reutilizar desde un script de línea de comandos.

Formato del contenedor (JSON, UTF-8)::

    {
      "v": 1,
      "kdf": "argon2id",
      "params": {"m": 65536, "t": 3, "p": 4},
      "salt": "<base64, 16 bytes>",
      "nonce": "<base64, 12 bytes>",
      "ciphertext": "<base64, texto cifrado + etiqueta GCM>"
    }

La cabecera (versión, KDF y parámetros) se autentica como *associated data*:
si alguien intenta degradar los parámetros, el descifrado falla.
"""

from __future__ import annotations

import base64
import json
import os
from dataclasses import dataclass

from argon2.low_level import Type, hash_secret_raw
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAGIC_VERSION = 1
SALT_LEN = 16
NONCE_LEN = 12
KEY_LEN = 32

# Parámetros de Argon2id (RFC 9106, segunda opción recomendada).
MEMORY_COST_KIB = 65536  # 64 MiB
TIME_COST = 3
PARALLELISM = 4


class CryptoError(Exception):
    """Error de cifrado o de integridad del contenedor."""


@dataclass(frozen=True, slots=True)
class KdfParams:
    """Parámetros de Argon2id que viajan en la cabecera y se autentican."""

    memory_cost_kib: int = MEMORY_COST_KIB
    time_cost: int = TIME_COST
    parallelism: int = PARALLELISM

    def as_dict(self) -> dict[str, int]:
        return {"m": self.memory_cost_kib, "t": self.time_cost, "p": self.parallelism}

    @classmethod
    def from_dict(cls, data: dict[str, int]) -> KdfParams:
        params = cls(
            memory_cost_kib=int(data["m"]),
            time_cost=int(data["t"]),
            parallelism=int(data["p"]),
        )
        params.validate()
        return params

    def validate(self) -> None:
        if not 8 * 1024 <= self.memory_cost_kib <= 1024 * 1024:
            raise CryptoError("memory_cost fuera de rango (8 MiB - 1 GiB)")
        if not 1 <= self.time_cost <= 10:
            raise CryptoError("time_cost fuera de rango (1 - 10)")
        if not 1 <= self.parallelism <= 16:
            raise CryptoError("parallelism fuera de rango (1 - 16)")


def derive_key(passphrase: str, salt: bytes, params: KdfParams | None = None) -> bytes:
    """Deriva una clave de 256 bits con Argon2id."""
    params = params or KdfParams()
    params.validate()
    if len(salt) != SALT_LEN:
        raise CryptoError(f"la sal debe tener {SALT_LEN} bytes")
    if not passphrase:
        raise CryptoError("la passphrase no puede estar vacía")
    return hash_secret_raw(
        secret=passphrase.encode("utf-8"),
        salt=salt,
        time_cost=params.time_cost,
        memory_cost=params.memory_cost_kib,
        parallelism=params.parallelism,
        hash_len=KEY_LEN,
        type=Type.ID,
    )


def _header_aad(version: int, kdf: str, params: dict[str, int]) -> bytes:
    return json.dumps(
        {"v": version, "kdf": kdf, "params": params},
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def encrypt(plaintext: bytes, passphrase: str, params: KdfParams | None = None) -> dict:
    """Cifra `plaintext` y devuelve el contenedor como diccionario serializable."""
    params = params or KdfParams()
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = derive_key(passphrase, salt, params)
    aad = _header_aad(MAGIC_VERSION, "argon2id", params.as_dict())
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, aad)
    return {
        "v": MAGIC_VERSION,
        "kdf": "argon2id",
        "params": params.as_dict(),
        "salt": base64.b64encode(salt).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
    }


def decrypt(container: dict, passphrase: str) -> bytes:
    """Descifra el contenedor y verifica la etiqueta de autenticación."""
    if container.get("v") != MAGIC_VERSION:
        raise CryptoError("versión de contenedor no soportada")
    if container.get("kdf") != "argon2id":
        raise CryptoError("KDF no soportada")
    params = KdfParams.from_dict(container["params"])
    salt = base64.b64decode(container["salt"])
    nonce = base64.b64decode(container["nonce"])
    ciphertext = base64.b64decode(container["ciphertext"])
    if len(salt) != SALT_LEN or len(nonce) != NONCE_LEN:
        raise CryptoError("sal o nonce con longitud inválida")
    key = derive_key(passphrase, salt, params)
    aad = _header_aad(MAGIC_VERSION, "argon2id", params.as_dict())
    try:
        return AESGCM(key).decrypt(nonce, ciphertext, aad)
    except InvalidTag as exc:
        raise CryptoError("integridad comprometida: etiqueta GCM inválida") from exc


def encrypt_text(text: str, passphrase: str, params: KdfParams | None = None) -> dict:
    return encrypt(text.encode("utf-8"), passphrase, params)


def decrypt_text(container: dict, passphrase: str) -> str:
    return decrypt(container, passphrase).decode("utf-8")


def save(container: dict, path: str) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(container, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.chmod(path, 0o600)


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)
