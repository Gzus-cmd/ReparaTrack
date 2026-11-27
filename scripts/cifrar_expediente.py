#!/usr/bin/env python3
"""Cifra o descifra un expediente de ReparaTrack con AES-256-GCM + Argon2id.

Uso::

    export RT_PASSPHRASE='frase de prueba'
    python scripts/cifrar_expediente.py encrypt --in expediente.json --out expediente.rtenc
    python scripts/cifrar_expediente.py decrypt --in expediente.rtenc --out recuperado.json
    python scripts/cifrar_expediente.py info    --in expediente.rtenc

Si no se define RT_PASSPHRASE, se solicita por consola.
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.security import crypto


def _passphrase() -> str:
    value = os.environ.get("RT_PASSPHRASE", "")
    if value:
        return value
    return getpass.getpass("Passphrase: ")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def cmd_encrypt(args: argparse.Namespace) -> int:
    plaintext = Path(args.input).read_bytes()
    container = crypto.encrypt(plaintext, _passphrase())
    crypto.save(container, args.output)
    print(f"entrada : {args.input} ({len(plaintext)} bytes)")
    print(f"salida  : {args.output}")
    print(f"sha256  : {_sha256(plaintext)}")
    print(f"kdf     : argon2id {container['params']}")
    print(f"nonce   : {container['nonce']}")
    return 0


def cmd_decrypt(args: argparse.Namespace) -> int:
    container = crypto.load(args.input)
    plaintext = crypto.decrypt(container, _passphrase())
    if args.output:
        Path(args.output).write_bytes(plaintext)
        print(f"salida  : {args.output}")
    print(f"sha256  : {_sha256(plaintext)}")
    print(f"bytes   : {len(plaintext)}")
    print("integridad: etiqueta GCM válida")
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    container = crypto.load(args.input)
    print(f"versión : {container.get('v')}")
    print(f"kdf     : {container.get('kdf')} {container.get('params')}")
    print(f"sal     : {container.get('salt')}")
    print(f"nonce   : {container.get('nonce')}")
    print(f"tamaño  : {len(container.get('ciphertext', ''))} caracteres base64")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_enc = sub.add_parser("encrypt", help="cifra un archivo")
    p_enc.add_argument("--in", dest="input", required=True)
    p_enc.add_argument("--out", dest="output", required=True)
    p_enc.set_defaults(func=cmd_encrypt)

    p_dec = sub.add_parser("decrypt", help="descifra y verifica")
    p_dec.add_argument("--in", dest="input", required=True)
    p_dec.add_argument("--out", dest="output")
    p_dec.set_defaults(func=cmd_decrypt)

    p_info = sub.add_parser("info", help="muestra la cabecera")
    p_info.add_argument("--in", dest="input", required=True)
    p_info.set_defaults(func=cmd_info)

    args = parser.parse_args()
    try:
        return args.func(args)
    except crypto.CryptoError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
