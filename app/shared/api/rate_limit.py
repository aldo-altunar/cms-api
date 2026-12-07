import time
from collections import deque
from threading import Lock
from typing import Callable, Deque, Dict, Optional

from fastapi import Request

from app.config import settings

MAX_TRACKED_CLIENTS = 10_000


class SlidingWindowRateLimiter:
    """Limite simple en memoria: ``limit`` peticiones por cliente cada ``window_seconds``.

    Vive en el proceso: se reinicia al reiniciar el servicio y no se comparte
    entre instancias. Suficiente para un despliegue de una sola instancia.
    """

    def __init__(self, limit: int, window_seconds: float, clock: Callable[[], float] = time.monotonic):
        self.limit = limit
        self.window_seconds = window_seconds
        self._clock = clock
        self._hits: Dict[str, Deque[float]] = {}
        self._lock = Lock()

    def allow(self, key: str) -> bool:
        now = self._clock()
        cutoff = now - self.window_seconds
        with self._lock:
            if len(self._hits) > MAX_TRACKED_CLIENTS:
                self._purge(cutoff)
            hits = self._hits.setdefault(key, deque())
            while hits and hits[0] <= cutoff:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            return True

    def _purge(self, cutoff: float) -> None:
        for key in [key for key, hits in self._hits.items() if not hits or hits[-1] <= cutoff]:
            del self._hits[key]


def client_ip(request: Request, trusted_header: Optional[str]) -> str:
    """IP del visitante para el limite de visitas.

    Detras del proxy de una plataforma, ``request.client`` es el proxy y todas las visitas
    compartirian un mismo limite. ``TRUSTED_CLIENT_IP_HEADER`` nombra la cabecera que la
    plataforma escribe con la IP real; se toma su ultimo valor, que es el que anadio el
    proxy (los anteriores los puede inventar el cliente).
    """
    if trusted_header:
        value = request.headers.get(trusted_header, "")
        candidates = [part.strip() for part in value.split(",") if part.strip()]
        if candidates:
            return candidates[-1]
    return request.client.host if request.client else "desconocido"


def client_key(request: Request) -> str:
    return client_ip(request, settings.client_ip_header)
