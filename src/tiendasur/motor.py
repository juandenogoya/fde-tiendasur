import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI, APIConnectionError, APITimeoutError, RateLimitError, InternalServerError 

from contrato import validar_con_reintento



RAIZ = Path(__file__).resolve().parents[2]

load_dotenv(RAIZ / ".env")

def _variable_obligatoria(nombre: str) -> str:
    valor = os.getenv(nombre)
    if not valor:
        raise RuntimeError(f"Falta {nombre} en el .env")
    return valor

GROQ_API_KEY = _variable_obligatoria("GROQ_API_KEY")
GROQ_MODEL = _variable_obligatoria("GROQ_MODEL")
NVIDIA_API_KEY = _variable_obligatoria("NVIDIA_API_KEY")
NVIDIA_MODEL = _variable_obligatoria("NVIDIA_MODEL")


RUTA_PROMPT = RAIZ / "prompts" / "agente_consulta_v1.md"
PROMPT_SISTEMA = RUTA_PROMPT.read_text(encoding="utf-8")


# ── Clientes ─────────────────────────────────────────────

cliente_groq = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
    timeout=30,
    max_retries=1,
)

cliente_nvidia = OpenAI(
    api_key=NVIDIA_API_KEY,
    base_url="https://integrate.api.nvidia.com/v1",
    timeout=30,
    max_retries=1,
)

# ── Errores ──────────────────────────────────────────────
ERRORES_TRANSITORIOS = (APIConnectionError, APITimeoutError, RateLimitError, InternalServerError)


# ── Llamadas a los clientes ──────────────────────────────

def llamar_groq(mensaje_usuario: str) -> str:
    respuesta = cliente_groq.chat.completions.create(
        model = os.getenv("GROQ_MODEL"),
        messages = [
            {"role": "system", "content": PROMPT_SISTEMA},
            {"role": "user", "content": mensaje_usuario}
        ],
        temperature = 0.2,
    )
    return respuesta.choices[0].message.content

if __name__ == "__main__":
    print(validar_con_reintento(llamar_groq, "Quiero devolver unas zapatillas que me quedaron chicas"))

