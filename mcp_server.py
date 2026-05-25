import sys
import json
import os

def listar_archivos():
    return ", ".join([f for f in os.listdir('.') if os.path.isfile(f)])

def leer_archivo(nombre_archivo):
    try:
        with open(nombre_archivo, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error: {str(e)}"

def main():
    for line in sys.stdin:
        try:
            request = json.loads(line)
            method = request.get("method")
            params = request.get("params", {})

            if method == "tools/list":
                # Aquí declaramos las capacidades del servidor
                tools = [
                    {"name": "leer_archivo", "description": "Lee el contenido de un archivo", "params": ["nombre_archivo"]},
                    {"name": "listar_archivos", "description": "Lista los archivos del directorio actual", "params": []}
                ]
                print(json.dumps({"result": tools}), flush=True)

            elif method == "leer_archivo":
                print(json.dumps({"result": leer_archivo(params["nombre_archivo"])}), flush=True)

            elif method == "listar_archivos":
                print(json.dumps({"result": listar_archivos()}), flush=True)

        except:
            continue

if __name__ == "__main__":
    main()