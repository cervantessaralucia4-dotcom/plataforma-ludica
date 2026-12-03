"""Utilidades de hash y verificación segura de contraseñas con PBKDF2-SHA256."""

import hashlib
import hmac
import secrets

ALGORITMO = "pbkdf2_sha256"
ITERACIONES = 600_000
TAMANO_SAL = 16


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-HMAC-SHA256 con sal aleatoria de 16 bytes."""
    sal = secrets.token_bytes(TAMANO_SAL)
    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal,
        ITERACIONES,
    )
    return f"{ALGORITMO}${ITERACIONES}${sal.hex()}${derivado.hex()}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica una contraseña contra un hash almacenado usando comparación constante."""
    try:
        algoritmo, iteraciones_txt, sal_hex, hash_hex = hash_guardado.split("$")
        if algoritmo != ALGORITMO:
            return False
        iteraciones = int(iteraciones_txt)
        sal = bytes.fromhex(sal_hex)
        esperado = bytes.fromhex(hash_hex)
    except (ValueError, TypeError):
        return False

    calculado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal,
        iteraciones,
    )
    return hmac.compare_digest(calculado, esperado)
