from app import app


def test_inicio():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert response.json["nombre"] == "Laboratorio DevSecOps"


def test_salud():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.json["estado"] == "saludable"


def test_productos_y_cabeceras():
    response = app.test_client().get("/api/v1/productos")
    assert response.status_code == 200
    assert len(response.json["productos"]) == 2
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
