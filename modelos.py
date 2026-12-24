import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
cliente = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url="https://api.groq.com/openai/v1")

for modelo in cliente.models.list().data:
    print(modelo.id)



load_dotenv()
cliente = OpenAI(api_key=os.getenv("NVIDIA_API_KEY"), base_url="https://integrate.api.nvidia.com/v1")

for modelo in cliente.models.list().data:
    if "nemotron" in modelo.id:
        print(modelo.id)


