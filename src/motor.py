import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI, APIConnectionError, APITimeoutError, RateLimitError, InternalServerError 
import time
from contrato import Entrada, validar_con_reintento
from pydantic import ValidationError



RAIZ = Path(__file__).resolve().parents[1]

load_dotenv(RAIZ / ".env")

def _variable_obligatoria(nombre: str) -> str:
    valor = os.getenv(nombre)
    if not valor:
        raise RuntimeError(f"Falta {nombre} en el .env")
    return valor

GROQ_API_KEY = _variable_obligatoria("GROQ_API_KEY")
GROQ_MODEL = _variable_obligatoria("GROQ_MODEL")

#NVIDIA_API_KEY = _variable_obligatoria("NVIDIA_API_KEY")
#NVIDIA_MODEL = _variable_obligatoria("NVIDIA_MODEL")


RUTA_PROMPT = RAIZ / "prompts" / "agente_consulta_v1.md"
PROMPT_SISTEMA = RUTA_PROMPT.read_text(encoding="utf-8")


# ── Clientes ─────────────────────────────────────────────

cliente_groq = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
    timeout=30,
    max_retries=1,
)

# Respaldo ante 429: pendiente de conectar
#cliente_nvidia = OpenAI(
#    api_key=NVIDIA_API_KEY,
#    base_url="https://integrate.api.nvidia.com/v1",
#    timeout=30,
#    max_retries=1,
#)

# ── Errores ──────────────────────────────────────────────
ERRORES_TRANSITORIOS = (APIConnectionError, APITimeoutError, RateLimitError, InternalServerError)

PRECIO_ENTRADA = 0.33   # USD por millón de tokens (Groq, 24/12/2026)
PRECIO_SALIDA = 0.71
mediciones = []

# ── Llamadas a los clientes ──────────────────────────────

def llamar_groq(mensaje_usuario: str) -> str:
    inicio = time.perf_counter()
    respuesta = cliente_groq.chat.completions.create(
        model = os.getenv("GROQ_MODEL"),
        messages = [
            {"role": "system", "content": PROMPT_SISTEMA},
            {"role": "user", "content": mensaje_usuario}
        ],
        temperature = 0.2,
    )

    latencia_ms = (time.perf_counter() - inicio) * 1000
    uso = respuesta.usage

    costo_usd = (uso.prompt_tokens * PRECIO_ENTRADA + uso.completion_tokens * PRECIO_SALIDA) / 1000000
    print(f"Costo: USD {costo_usd:.6f}")
    print(uso.completion_tokens_details)

    
    print(f"Tokens: entrada {uso.prompt_tokens}, salida {uso.completion_tokens}")
    print(f"Latencia: {latencia_ms:.0f} ms")

    mediciones.append({
        "tokens_entrada": uso.prompt_tokens,
        "tokens_salida": uso.completion_tokens,
        "costo_usd": costo_usd,
        "latencia_ms": latencia_ms,
    })

    return respuesta.choices[0].message.content

if __name__ == "__main__":
    consultas = [
    "Hola",
    "Quiero devolver unas zapatillas que me quedaron chicas",
    "¿Dónde está mi pedido 45821?",
    "Me llegó un producto roto, quiero un cambio",
    "Tengo un problema con la factura de mi compra, necesito que me ayuden con el talle de un producto",
    "Necesito ayuda para encontrar un regalo para mi mamá, que le gustan los perfumes y los libros",

    ]

    resumen = []


    for consulta in consultas:
        mediciones.clear()

        try:
            entrada = Entrada(consulta=consulta)
            print(validar_con_reintento(llamar_groq, entrada.consulta))

        except ERRORES_TRANSITORIOS as e:
            print({"ok": False, "error": "api_no_disponible", "detalle": type(e).__name__})
            continue

        except ValidationError as e:
            print({"ok": False, "error": "entrada_invalida", "detalle": e.errors()[0]["msg"]})
            continue

        print(mediciones)
    
        costo_total = sum(m["costo_usd"] for m in mediciones)
        latencia_total = sum(m["latencia_ms"] for m in mediciones)
        print(f"Total: {len(mediciones)} llamada(s), USD {costo_total:.6f}, {latencia_total:.0f} ms")
        
        resumen.append({"costo_usd": costo_total, "latencia_ms": latencia_total})

    if resumen:
        costo_prom = sum(r["costo_usd"] for r in resumen) / len(resumen)
        latencia_prom = sum(r["latencia_ms"] for r in resumen) / len(resumen)
        print(f"Promedio: USD {costo_prom:.6f}, {latencia_prom:.0f} ms")
    else:
        print("Sin Mediciones: No hubo consultas exitosas")
