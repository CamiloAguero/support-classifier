# Importación de sistema
import os
import json
from dotenv import load_dotenv
from enum import Enum

# Importación de pydantic (Validación)
from pydantic import BaseModel, ValidationError, Field

# Importación de gemini
import google.generativeai as genai

# Traer el API Key de Google Gemini
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

# Validación de API Key
if api_key:
    genai.configure(api_key=api_key)


# Opciones
class CatgoriaReclamo(str, Enum):
    PRODUCTO_DEFECTUOSO = "Producto_defectuoso"
    ENVIO_TARDIO = "Envio_tardio"
    FACTURACION = "Facturacion"
    OTRO = "Otro"


class SentimientoReclamo(str, Enum):
    POSITIVO = "Positivo"
    NEUTRAL = "Neutral"
    NEGATIVO = "Negativo"


# Modelo de datos
class Clasificacion(BaseModel):
    categoria: CatgoriaReclamo = Field(..., description="Categoría del reclamo")
    prioridad: int = Field(..., gt=0, lt=6, description="Prioridad del reclamo")
    resumen: str = Field(..., description="Breve resumen del reclamo (Max 10 palabras)")
    sentimiento: SentimientoReclamo = Field(
        ..., description="Sentimiento del reclamo: Positivo, Neutral o Negativo"
    )


# Función principal
def calificacion_correo(correo: str) -> dict:
    # Validación de API Key
    if not api_key:
        return {"error": "No existe ningun API Key de Google"}

    try:
        # Prompt del sistema
        system_prompt = """
        Eres un atendedor de reclamo de una super empresa.
        Debes analizar el correo que ingresa.
        Tu salida debe ser un JSON estricto que cumpla con lo siguiente:
        {
            "categoria": "Producto_defectuoso" | "Envio_tardio" | "Facturacion" | "Otro",
            "prioridad": "int" del 1 al 5, siendo 1 la menos prioritaria y la 5 la más prioritaria,
            "resumen": "String" de Maxímo 10 palabras,
            "sentimiento": "Positivo" | "Neutral" | "Negativo"
        }
        """

        # Motor de IA
        motor_ia = genai.GenerativeModel(
            "gemini-flash-latest",
            system_instruction=system_prompt,
            generation_config={"response_mime_type": "application/json"},
        )

        # Consultamos a la IA
        response = motor_ia.generate_content(correo)

        # Parseamos a json
        contenido_json = json.loads(response.text)

        # Validación por Pydantic
        analisis = Clasificacion(**contenido_json)

        # Retornar el diccionario limpio
        return analisis.model_dump()

    except ValidationError as e:
        return {"error": f"validación {e}"}

    except Exception as e:
        return {"error": f"{e}"}


if __name__ == "__main__":
    correo = "El producto llegó roto y necesito un reembolso urgente."
    resultado = calificacion_correo(correo)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))

    correo = "Es el colmo, compré la licuadora modelo X200 la semana pasada y ya no enciende. Exijo una solución inmediata o iré al consumidor. Pesimo servicio."
    resultado = calificacion_correo(correo)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))

    correo = "Hola, buenos días. Quería consultar el estado de mi pedido #12345. Se suponía que llegaba ayer pero aún no tengo noticias. Quedo atento, gracias."
    resultado = calificacion_correo(correo)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))

    correo = "Estimados, me llegó un cobro duplicado en la tarjeta de crédito este mes. ¿Me pueden indicar cómo proceder para anular uno? Gracias."
    resultado = calificacion_correo(correo)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
