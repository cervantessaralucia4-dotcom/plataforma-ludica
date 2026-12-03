"""Utilidades de fecha y hora en zona horaria de Colombia."""

from datetime import datetime, timedelta, timezone

ZONA_COLOMBIA = timezone(timedelta(hours=-5))


def ahora_colombia() -> datetime:
    """Devuelve la fecha y hora actual en Colombia (UTC-5) sin zona horaria."""
    return datetime.now(ZONA_COLOMBIA).replace(tzinfo=None)
