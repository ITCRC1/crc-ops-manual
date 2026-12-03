"""Fechas para mostrar en documentos, en hora de Costa Rica (UTC-6, sin horario de verano)."""

from datetime import datetime, timedelta, timezone

_CR = timezone(timedelta(hours=-6))


def fecha_cr(dt: datetime | None, con_hora: bool = True) -> str:
    if not dt:
        return ""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    local = dt.astimezone(_CR)
    return local.strftime("%d/%m/%Y %H:%M" if con_hora else "%d/%m/%Y")
