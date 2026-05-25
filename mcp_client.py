import subprocess
import json
import os
from groq import Groq
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Inicializar cliente de Groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# 1. Iniciar servidor
server_process = subprocess.Popen(
    ["python", "mcp_server.py"], 
    stdin=subprocess.PIPE, 
    stdout=subprocess.PIPE, 
    text=True
)

# 2. Descubrimiento de herramientas (Dinámico)
server_process.stdin.write(json.dumps({"method": "tools/list"}) + "\n")
server_process.stdin.flush()
server_tools = json.loads(server_process.stdout.readline())["result"]

# Convertimos las herramientas del servidor al formato que Groq entiende
groq_tools = [
    {
        "type": "function",
        "function": {
            "name": t["name"],
            "description": t["description"]
        }
    } for t in server_tools
]

def chat(user_input):
    messages = [{"role": "user", "content": user_input}]
    
    # Primera llamada a Groq
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile", 
        messages=messages, 
        tools=groq_tools
    )
    msg = response.choices[0].message
    
    if msg.tool_calls:
        tool = msg.tool_calls[0]
        # Ejecutar en servidor
        server_process.stdin.write(json.dumps({
            "method": tool.function.name, 
            "params": json.loads(tool.function.arguments)
        }) + "\n")
        server_process.stdin.flush()
        
        result = json.loads(server_process.stdout.readline())["result"]
        
        # Respuesta final
        messages.append(msg)
        messages.append({
            "role": "tool", 
            "tool_call_id": tool.id, 
            "name": tool.function.name, 
            "content": result
        })
        
        final = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=messages)
        print(f"Agente: {final.choices[0].message.content}")
    else:
        print(f"Agente: {msg.content}")

# --- Ejecución Interactiva ---
if __name__ == "__main__":
    print("--- Agente IA MCP Iniciado (Escribe 'salir' para terminar) ---")
    while True:
        try:
            user_input = input("\nTu: ")
            if user_input.lower() in ["salir", "exit", "quit"]:
                print("Agente: ¡Hasta luego!")
                break
            
            chat(user_input)
            
        except KeyboardInterrupt:
            print("\nAgente: ¡Hasta luego!")
            break