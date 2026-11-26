"""Aplicación didáctica mínima para DevOps/DevSecOps."""
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    return jsonify(nombre="Laboratorio DevSecOps", mensaje="Pipeline CI/CD listo", version="1.0.0")


@app.get("/health")
def health():
    return jsonify(estado="saludable"), 200


@app.get("/api/v1/productos")
def productos():
    return jsonify(productos=[{"id": 1, "nombre": "teclado", "precio": 25000}, {"id": 2, "nombre": "mouse", "precio": 12000}])


@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    response.headers["Cache-Control"] = "no-store"
    return response


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
