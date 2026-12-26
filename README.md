# Tienda Sur: motor LLM para atención de postventa

Este proyecto desarrolla una solución que acompaña a los agentes de servicio al cliente de Tienda Sur en el área de soporte de postventa. Recibe la consulta de un cliente, la clasifica y propone una respuesta que después revisa una persona.

Trabaja sobre tres situaciones, y clasifica como `otra` lo que no corresponde a ninguna:

- Devoluciones
- Cambios
- Estado de pedidos

Cada respuesta es validada vs un contrato de datos.
Se calcula e informa el consumo de tokens, costo en USD y latencia.

> Utilizamos un Caso Simulado que fue desarrollado para el curso Forward Deployed Engineer de Coderhouse.

## Cómo funciona
Ingresa la consulta.
En la Entrada, analiza si cumple o no con el contrato, si es positivo avanza al LLM, sino regresa como Entrada Invalida.
Si la API esta disponible el LLM recibe y envia Salida, caso contrario informa que la API no esta disponible.

## Requisitos

- Python 3.11 o superior
- Git
- Una clave de API de Groq, que se crea en <https://console.groq.com/keys>

Groq: openai/gpt-oss-120b, Modelo principal
NVIDIA: nvidia/nemotron-3.5-lightning-30b-a3b, Respaldo (fallback) ante el error 429 (Pendiente de Conectar)

## Instalación
1. Clonar el repositorio y entrar en la carpeta:

   ```powershell
   git clone https://github.com/juandenogoya/fde-tiendasur.git
   cd fde-tiendasur
   ```

2. Crear el entorno virtual y activarlo:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Instalar las dependencias, que están listadas en `requirements.txt`:
   ```powershell
   pip install -r requirements.txt
   ```

## Configuración
1. Crear el archivo `.env` a partir del ejemplo:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Abrir `.env` y completar:
GROQ_API_KEY=La clave de API de Groq 
GROQ_MODEL=openai/gpt-oss-120b

El archivo `.env` está en `.gitignore` y no se sube al repositorio.

## Ejecución
Desde la raíz del proyecto, con el entorno virtual activado:

```powershell
python src\tiendasur\motor.py
```
Procesa seis consultas de ejemplo. La primera ("Hola") es inválida a propósito, para mostrar que se frena antes de llamar al modelo:

```
{'ok': False, 'error': 'entrada_invalida', 'detalle': 'String should have at least 5 characters'}
```

Por cada una de las otras cinco muestra los tokens, el costo, la latencia y la respuesta validada. Al final, el promedio:

```
Total: 1 llamada(s), USD 0.000308, 731 ms
Promedio: USD 0.000321, 756 ms
```

Los textos y los valores cambian en cada ejecución. 
El costo se calcula con los precios de Groq del 24/12/2026, definidos en `motor.py`.

### Probar la validación sin clave de API

```powershell
python src\tiendasur\contrato.py
```

Utiliza respuestas simuladas y muestra una salida válida, los campos que fallan en las inválidas, el reintento y el error estructurado.

## Estructura

```
├── README.md
├── requirements.txt               dependencias del proyecto
├── .env.example                   variables de entorno necesarias, sin claves
├── .gitignore                     archivos que no se suben al repositorio
├── modelos.py                     utilidad: lista los modelos de Groq y NVIDIA (requiere ambas claves)
├── prompts/
│   └── agente_consulta_v1.md      prompt de sistema
└── src/
    └── tiendasur/
        ├── contrato.py            clases Entrada y Salida, validación y reintento
        └── motor.py               llamada al modelo, medición y manejo de errores
```

## Errores que informa
entrada_invalida: La consulta no cumple el contrato de Entrada
respuesta_invalida: La respuesta del modelo no cumple el contrato de Salida después de un reintento
api_no_disponible: Falla la conexión, se agota el tiempo, supera el límite de uso o hay un error del servidor.

## Límites actuales
- El modelo todavía no consulta documentos de la tienda y puede mencionar condiciones que no existen. Por eso, toda respuesta debe revisarla una persona.
- Cada consulta recibe una sola categoría, aunque el cliente plantee dos temas.

