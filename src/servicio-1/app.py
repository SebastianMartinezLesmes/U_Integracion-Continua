
from flask import Flask, jsonify
from datetime import datetime
import os

app = Flask(__name__)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "servicio": "Servicio 1",
        "estado": "Funcionando",
        "mensaje": "API principal ejecutándose correctamente"
    })


@app.route("/api/info", methods=["GET"])
def info():
    return jsonify({
        "servicio": "Servicio 1",
        "descripcion": "API principal del proyecto de Integración Continua",
        "fecha": datetime.now().isoformat(),
        "estado": "Disponible"
    })


@app.route("/api/saludo", methods=["GET"])
def saludo():
    return jsonify({
        "servicio": "Servicio 1",
        "mensaje": "Hola desde el Servicio 1",
        "respuesta": "Comunicación entre contenedores exitosa"
    })


@app.route("/api/version", methods=["GET"])
def version():
    """Informa la versión desplegada y la herramienta de CI que construyó la imagen."""
    return jsonify({
        "servicio": "Servicio 1",
        "version": os.getenv("APP_VERSION", "3.0.0"),
        "construido_por": os.getenv("CI_PROVIDER", "local")
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "estado": "healthy",
        "servicio": "servicio-1"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
