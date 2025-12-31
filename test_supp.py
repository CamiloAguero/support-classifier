import pytest
import os
from support import Clasificacion, calificacion_correo
from pydantic import ValidationError


# TEST 1
def test_modelo_valido():
    datos = {
        "categoria": "Producto_defectuoso",
        "prioridad": 5,
        "resumen": "Producto llegó malo.",
        "sentimiento": "Positivo",
    }

    modelo = Clasificacion(**datos)
    assert modelo.prioridad == 5
    assert modelo.sentimiento == "Positivo"


# TEST 2
def test_modelo_invalido():
    datos = {"categoria": "Producto_defectuoso", "prioridad": 6, "sentimiento": "Nulo"}

    with pytest.raises(ValidationError):
        Clasificacion(**datos)


# TEST 3
@pytest.mark.skipif(os.getenv("GOOGLE_API_KEY") is None, reason="No hay API Key")
def test_api_google():
    correo = "El producto llegó roto y necesito un reembolso urgente."
    resultado = calificacion_correo(correo)

    assert "prioridad" in resultado
    assert resultado["categoria"] == "Producto_defectuoso"
