"""Pruebas del cifrado de expedientes (AES-256-GCM + Argon2id)."""

from __future__ import annotations

import base64

import pytest

from app.security import crypto

PASSPHRASE = "frase-de-prueba-undc"
EXPEDIENTE = '{"orden": 42, "cliente": "Alumno UNDC", "documento": "12345678"}'


def test_ida_y_vuelta_conserva_el_contenido():
    container = crypto.encrypt_text(EXPEDIENTE, PASSPHRASE)
    assert crypto.decrypt_text(container, PASSPHRASE) == EXPEDIENTE


def test_el_cifrado_no_expone_el_texto_plano():
    container = crypto.encrypt_text(EXPEDIENTE, PASSPHRASE)
    crudo = base64.b64decode(container["ciphertext"])
    assert b"Alumno UNDC" not in crudo
    assert b"12345678" not in crudo


def test_passphrase_incorrecta_falla():
    container = crypto.encrypt_text(EXPEDIENTE, PASSPHRASE)
    with pytest.raises(crypto.CryptoError, match="integridad"):
        crypto.decrypt_text(container, "otra-frase")


def test_manipulacion_del_cifrado_se_detecta():
    container = crypto.encrypt_text(EXPEDIENTE, PASSPHRASE)
    crudo = bytearray(base64.b64decode(container["ciphertext"]))
    crudo[0] ^= 0x01
    container["ciphertext"] = base64.b64encode(bytes(crudo)).decode("ascii")
    with pytest.raises(crypto.CryptoError):
        crypto.decrypt_text(container, PASSPHRASE)


def test_manipulacion_de_la_cabecera_se_detecta():
    container = crypto.encrypt_text(EXPEDIENTE, PASSPHRASE)
    container["params"]["t"] = 1
    with pytest.raises(crypto.CryptoError):
        crypto.decrypt_text(container, PASSPHRASE)


def test_dos_cifrados_del_mismo_texto_difieren():
    a = crypto.encrypt_text(EXPEDIENTE, PASSPHRASE)
    b = crypto.encrypt_text(EXPEDIENTE, PASSPHRASE)
    assert a["nonce"] != b["nonce"]
    assert a["salt"] != b["salt"]
    assert a["ciphertext"] != b["ciphertext"]


def test_parametros_fuera_de_rango_se_rechazan():
    with pytest.raises(crypto.CryptoError):
        crypto.KdfParams(memory_cost_kib=1024).validate()
    with pytest.raises(crypto.CryptoError):
        crypto.KdfParams(time_cost=0).validate()


def test_passphrase_vacia_se_rechaza():
    with pytest.raises(crypto.CryptoError):
        crypto.encrypt_text(EXPEDIENTE, "")
