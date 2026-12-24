from enum import Enum
from pydantic import BaseModel, Field, ValidationError

class Categoria(str, Enum):
    estado_pedido = "estado_pedido"
    cambio = "cambio"
    devolucion = "devolucion"
    otro = "otra"

class Rol(str, Enum):
    atencion = "atencion"
    supervisor = "supervisor"
    logistica = "logistica"
    ventas = "ventas"
    finanzas = "finanzas"

class Entrada(BaseModel):
    consulta: str = Field(min_length=5, max_length=1000)
    id_pedido: int | None = Field(default=None, ge=10000, le=99999999)
    rol: Rol = Rol.atencion 

class Salida(BaseModel):
    categoria: Categoria
    respuesta_sugerida: str = Field(min_length=20, max_length=800)
    requiere_humano: bool
    confianza: float = Field(ge=0, le=1)


def errores_legibles(e):
    # Convierte los errores de Pydantic en una lista simple: qué campo falló y por qué.
    # Si el JSON está roto, "loc" viene vacío y lo marcamos como "(json completo)".
    return [{"campo": " -> ".join(map(str, err["loc"])) or "(json completo)",
             "problema": err["msg"]} for err in e.errors()]

def validar_con_reintento(llamar_llm, consulta):
    prompt = consulta                      # el primer intento usa la consulta tal cual
    for intento in (1, 2):                 # como máximo, 2 intentos
        # 1) Llamo al modelo con el prompt actual
        texto = llamar_llm(prompt)
        try:
            # 2) Si el texto cumple el contrato, salgo enseguida con ok=True
            return {"ok": True, "salida": Salida.model_validate_json(texto)}
        except ValidationError as e:
            # 3) Si falla, armo un prompt nuevo: la consulta original
            #    + la lista de campos que fallaron, para que el modelo los corrija
            errores = errores_legibles(e)
            print(f"Intento {intento} falló: {errores}")
            prompt = (f"{consulta}\n\nTu respuesta anterior no cumplió el formato. "
                      f"Corregí estos campos y devolvé solo el JSON: {errores}")
    # 4) Si llegué acá, fallaron los 2 intentos: devuelvo un error estructurado
    #    con el detalle del último intento, en vez de romper el sistema
    return {"ok": False, "error": "respuesta_invalida", "detalle": errores}

def llm_simulado(prompt):
    # Hace de modelo: si el prompt trae la corrección, responde bien;
    # si no, responde la versión con 3 errores
    if "no cumplió el formato" in prompt:
        return respuestas_del_llm[0]
    return respuestas_del_llm[1]



if __name__ == "__main__":
    respuestas_del_llm = [
    '{"categoria": "devolucion", "respuesta_sugerida": "Podés devolverlo dentro de los 30 días.", "requiere_humano": false, "confianza": 0.92}',
    '{"categoria": "reembolso", "respuesta_sugerida": "Ok", "requiere_humano": false, "confianza": 1.4}',
    '{"categoria": "cambio", "respuesta_sugerida": "Te ayudo con el cambio de talle."',
    ]

    for i, texto in enumerate(respuestas_del_llm, start=1):
        try:
            salida = Salida.model_validate_json(texto)
            print(f"Respuesta {i}: válida -> {salida.categoria.value}, confianza {salida.confianza}")
        except ValidationError as e:
            print(f"Respuesta {i}: {e.error_count()} error(es)")
            for error in e.errors():
                campo = " -> ".join(map(str, error["loc"])) or "(json completo)"
                print(f"  [{campo}] {error['type']}: {error['msg']}")

    print(validar_con_reintento(llm_simulado, "Quiero devolver unas zapatillas"))
    print(validar_con_reintento(lambda p: respuestas_del_llm[2], "Quiero cambiar el talle"))
