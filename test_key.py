import os
from dotenv import load_dotenv
from google import genai

# 1. Cargar entorno
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

print("-" * 30)
if not api_key:
    print("❌ ERROR CRÍTICO: Python NO está leyendo el archivo .env")
    print("   Asegúrate de que el archivo se llame '.env' y esté en la misma carpeta.")
else:
    # Mostramos solo los primeros 5 caracteres para verificar (seguridad)
    print(f"✅ Llave encontrada: {api_key[:5]}...*******")
    
    # 2. Probar conexión real
    try:
        print("📡 Probando conexión con Google...")
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model='gemini-2.0-flash', 
            contents='Di "Conexión Exitosa" si me lees.'
        )
        print(f"🤖 RESPUESTA GEMINI: {response.text}")
        print("✅ ¡TODO FUNCIONA! Ya puedes usar el script de video.")
    except Exception as e:
        print(f"❌ LA LLAVE EXISTE PERO FALLÓ: {e}")
        print("   -> Si el error es 403: La llave es incorrecta o el proyecto no tiene permisos.")
        print("   -> Si el error es 404: El modelo no existe (raro en la nueva librería).")
print("-" * 30)