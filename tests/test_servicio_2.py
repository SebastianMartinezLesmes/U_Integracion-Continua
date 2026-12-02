import unittest
from unittest import mock

import requests

from tests.cargador import cargar

modulo = cargar("app_servicio_2", "src/servicio-2/app.py")


class RespuestaFalsa:
    def __init__(self, datos, codigo=200):
        self._datos, self.status_code = datos, codigo

    def json(self):
        return self._datos

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(f"HTTP {self.status_code}")


class PruebasServicio2(unittest.TestCase):
    def setUp(self):
        modulo.app.config["TESTING"] = True
        self.cliente = modulo.app.test_client()

    def test_home(self):
        r = self.cliente.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["servicio"], "Servicio 2")

    def test_health(self):
        self.assertEqual(self.cliente.get("/health").get_json()["estado"], "healthy")

    def test_comunicacion_exitosa(self):
        saludo = {"servicio": "Servicio 1", "mensaje": "Hola desde el Servicio 1"}
        with mock.patch.object(modulo.requests, "get", lambda url, timeout: RespuestaFalsa(saludo)):
            r = self.cliente.get("/api/comunicacion")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["estado"], "Exitoso")
        self.assertEqual(r.get_json()["respuesta_servicio_1"], saludo)

    def test_comunicacion_servicio_1_caido(self):
        def falla(url, timeout):
            raise requests.exceptions.ConnectionError("sin conexión")
        with mock.patch.object(modulo.requests, "get", falla):
            r = self.cliente.get("/api/comunicacion")
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.get_json()["estado"], "Error")

    def test_estado_general_operativo(self):
        def falso_get(url, timeout):
            if url.endswith("/health"):
                return RespuestaFalsa({"estado": "healthy"})
            return RespuestaFalsa({"version": "3.0.0", "construido_por": "jenkins"})
        with mock.patch.object(modulo.requests, "get", falso_get):
            datos = self.cliente.get("/api/estado-general").get_json()
        self.assertEqual(datos["estado"], "Operativo")
        self.assertEqual(datos["version_servicio_1"]["construido_por"], "jenkins")

    def test_estado_general_degradado(self):
        def falla(url, timeout):
            raise requests.exceptions.Timeout("tiempo agotado")
        with mock.patch.object(modulo.requests, "get", falla):
            r = self.cliente.get("/api/estado-general")
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.get_json()["estado"], "Degradado")


if __name__ == "__main__":
    unittest.main()
