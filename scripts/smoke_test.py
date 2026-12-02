#!/usr/bin/env python3
"""Prueba de humo de la plataforma (solo biblioteca estándar).

Espera a que los servicios respondan y valida los endpoints clave, incluida
la comunicación Servicio 2 -> Servicio 1. Es el mismo script para Jenkins,
Travis CI, Codeship y GitHub Actions.

Variables de entorno (opcionales):
  SERVICIO_1_URL  (por defecto http://localhost:5000)
  SERVICIO_2_URL  (por defecto http://localhost:5001)
  SMOKE_TIMEOUT   segundos máximos de espera (por defecto 60)
"""
import json
import os
import sys
import time
import urllib.request

S1 = os.getenv("SERVICIO_1_URL", "http://localhost:5000").rstrip("/")
S2 = os.getenv("SERVICIO_2_URL", "http://localhost:5001").rstrip("/")
ESPERA = int(os.getenv("SMOKE_TIMEOUT", "60"))


def get_json(url):
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def esperar(url):
    limite = time.time() + ESPERA
    while True:
        try:
            get_json(url)
            return
        except Exception as e:  # noqa: BLE001
            if time.time() > limite:
                raise SystemExit(f"FALLO: {url} no respondió en {ESPERA}s ({e})")
            time.sleep(2)


COMPROBACIONES = [
    ("Servicio 1 /health", f"{S1}/health", lambda d: d["estado"] == "healthy"),
    ("Servicio 2 /health", f"{S2}/health", lambda d: d["estado"] == "healthy"),
    ("Servicio 1 /api/version", f"{S1}/api/version", lambda d: "version" in d),
    ("Comunicación S2 -> S1", f"{S2}/api/comunicacion", lambda d: d["estado"] == "Exitoso"),
    ("Estado general", f"{S2}/api/estado-general", lambda d: d["estado"] == "Operativo"),
]


def main():
    esperar(f"{S1}/health")
    esperar(f"{S2}/health")
    fallos = 0
    for nombre, url, valida in COMPROBACIONES:
        try:
            codigo, datos = get_json(url)
            ok = codigo == 200 and valida(datos)
        except Exception as e:  # noqa: BLE001
            ok, datos = False, str(e)
        print(f"[{'OK' if ok else 'FALLO'}] {nombre}")
        if not ok:
            print(f"       detalle: {datos}")
            fallos += 1
    print(f"\nResultado: {len(COMPROBACIONES) - fallos}/{len(COMPROBACIONES)} comprobaciones exitosas")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
