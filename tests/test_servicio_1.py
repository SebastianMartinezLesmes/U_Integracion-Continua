import os
import unittest
from unittest import mock

from tests.cargador import cargar

modulo = cargar("app_servicio_1", "src/servicio-1/app.py")


class PruebasServicio1(unittest.TestCase):
    def setUp(self):
        modulo.app.config["TESTING"] = True
        self.cliente = modulo.app.test_client()

    def test_home(self):
        r = self.cliente.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["servicio"], "Servicio 1")

    def test_info(self):
        datos = self.cliente.get("/api/info").get_json()
        self.assertEqual(datos["estado"], "Disponible")
        self.assertIn("fecha", datos)

    def test_saludo(self):
        datos = self.cliente.get("/api/saludo").get_json()
        self.assertEqual(datos["mensaje"], "Hola desde el Servicio 1")

    def test_health(self):
        r = self.cliente.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json(), {"estado": "healthy", "servicio": "servicio-1"})

    def test_version_por_defecto(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("APP_VERSION", None)
            os.environ.pop("CI_PROVIDER", None)
            datos = self.cliente.get("/api/version").get_json()
        self.assertEqual(datos["version"], "3.0.0")
        self.assertEqual(datos["construido_por"], "local")

    def test_version_desde_entorno(self):
        with mock.patch.dict(os.environ, {"APP_VERSION": "9.9.9", "CI_PROVIDER": "travis"}):
            datos = self.cliente.get("/api/version").get_json()
        self.assertEqual(datos["version"], "9.9.9")
        self.assertEqual(datos["construido_por"], "travis")


if __name__ == "__main__":
    unittest.main()
