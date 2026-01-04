import google.generativeai as genai

# Pega tu API KEY aquí
API_KEY = "AIzaSyCSF8i-MgemE2r70LwbynrdiOhmnI-WmU8"
genai.configure(api_key=API_KEY)

print("🔍 Buscando modelos disponibles para ti...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"✅ Disponible: {m.name}")
except Exception as e:
    print(f"❌ Error: {e}")