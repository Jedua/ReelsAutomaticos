import os
import random
import time
import warnings
import re
import asyncio
from dotenv import load_dotenv

# --- 1. SILENCIAR ADVERTENCIAS ---
warnings.filterwarnings("ignore")
os.environ["GRPC_VERBOSITY"] = "ERROR"
os.environ["GLOG_minloglevel"] = "2"

# --- 2. PARCHE ANTI-ZOMBIE ---
from moviepy.audio.io.AudioFileClip import AudioFileClip
def monkey_patch_close_proc(self):
    try:
        if self.proc:
            self.proc.terminate()
            self.proc = None
    except Exception: pass
from moviepy.audio.io.readers import FFMPEG_AudioReader
FFMPEG_AudioReader.close_proc = monkey_patch_close_proc

# --- PARCHE PILLOW ---
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS

from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, CompositeAudioClip
import moviepy.audio.fx.all as afx 
from moviepy.config import change_settings

# --- LIBRERÍA DE VOZ VIRAL ---
import edge_tts 

import google.generativeai as genai

# --- 3. CONFIGURACIÓN IMAGEMAGICK ---
possible_paths = [
    r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe",
    r"C:\Program Files\ImageMagick-7.1.1-Q16-HDRI\magick.exe",
    r"C:\Program Files\ImageMagick-7.1.2-Q16\magick.exe"
]

imagemagick_found = False
for path in possible_paths:
    if os.path.exists(path):
        change_settings({"IMAGEMAGICK_BINARY": path})
        print(f"✅ ImageMagick detectado en: {path}")
        imagemagick_found = True
        break

if not imagemagick_found:
    print("⚠️ ADVERTENCIA: No encontré ImageMagick. El video se hará SIN TEXTO.")

# --- 4. TUS DATOS ---
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

CARPETA_VIDEOS = "./videos"      
CARPETA_MUSICA = "./musica"
OUTPUT_VIDEO = "reel_final.mp4"
OUTPUT_TXT = "datos.txt"

if not API_KEY:
    print("❌ ERROR: No se encontró la GEMINI_API_KEY en el archivo .env")
    exit()

genai.configure(api_key=API_KEY)

# --- UTILIDADES ---
def seleccionar_archivo_random(carpeta, extensiones):
    if not os.path.exists(carpeta): 
        os.makedirs(carpeta)
        return None
    archivos = [f for f in os.listdir(carpeta) if f.lower().endswith(extensiones)]
    if not archivos: return None
    return os.path.join(carpeta, random.choice(archivos))

def encontrar_mejor_modelo():
    print("🔎 Buscando modelo IA...")
    try:
        modelos = list(genai.list_models())
        modelos_generativos = [m for m in modelos if 'generateContent' in m.supported_generation_methods]
        for m in modelos_generativos:
            if 'flash' in m.name and '1.5' in m.name: return m.name
        for m in modelos_generativos:
            if 'flash' in m.name: return m.name
        if modelos_generativos: return modelos_generativos[0].name
    except: pass
    return 'gemini-1.5-flash'

def obtener_datos_gemini():
    nombre_modelo = encontrar_mejor_modelo()
    print(f"🤖 Conectando con: {nombre_modelo}...")
    model = genai.GenerativeModel(nombre_modelo)
    
    prompt = """
    Eres un creador de contenido de motos con personalidad dual: Ingeniero experto y Biker sarcástico.
    Elige ALEATORIAMENTE una categoría:
    1. DATO TÉCNICO (Curiosidad ingeniería/física motos).
    2. HUMOR SARCÁSTICO (Situaciones irónicas de bikers).
    3. LOGICA BIKER (Pensamientos irracionales).

    Formato de respuesta ESTRICTO (Usa las etiquetas exactas):
    TEXTO: [Frase video, máx 6 palabras, Mayúsculas, Impactante]
    VOZ: [Narración. Máx 2 frases cortas]
    CAPTION: [Escribe una descripción atractiva. AL FINAL AGREGA 5 HASHTAGS (Ej: #motos #biker #speed ...)]
    SHORTS: [Título clickbait para YouTube + #shorts (Máx 70 chars)]
    """

    try:
        response = model.generate_content(prompt)
        raw_text = response.text
        
        texto_match = re.search(r"TEXTO:\s*(.*?)\s*(?=VOZ:|CAPTION:|SHORTS:|$)", raw_text, re.DOTALL | re.IGNORECASE)
        voz_match = re.search(r"VOZ:\s*(.*?)\s*(?=TEXTO:|CAPTION:|SHORTS:|$)", raw_text, re.DOTALL | re.IGNORECASE)
        caption_match = re.search(r"CAPTION:\s*(.*?)\s*(?=TEXTO:|VOZ:|SHORTS:|$)", raw_text, re.DOTALL | re.IGNORECASE)
        shorts_match = re.search(r"SHORTS:\s*(.*?)\s*(?=TEXTO:|VOZ:|CAPTION:|$)", raw_text, re.DOTALL | re.IGNORECASE)

        texto = "MOTO TECH"
        voz = "Las motos son increíbles."
        caption = "Comenta tu moto favorita\n\n#motos #biker #vida #speed #ruta"
        shorts = "Video de Motos #shorts"

        if texto_match: texto = texto_match.group(1).strip()
        if voz_match: voz = voz_match.group(1).strip()
        if caption_match: caption = caption_match.group(1).strip()
        if shorts_match: shorts = shorts_match.group(1).strip()
            
        texto = texto.replace('*', '').replace('"', '')
            
        print(f"   ✅ Guion generado: {texto}")
        return texto, voz, caption, shorts

    except Exception as e:
        print(f"   ❌ Error IA: {e}")
        return "MODO OFFLINE", "Sin conexión.", "#offline", "Offline #shorts"

# --- CONFIGURACIÓN DE VOCES VIRALES ---
async def generar_audio_edge_async(texto, archivo_salida):
    # Aquí están las voces más famosas (Las "Loquendo" modernas)
    voces_virales = [
        "es-MX-JorgeNeural",   # 🇲🇽 EL CLÁSICO: Voz de hombre mexicano estándar (Muy usada).
        "es-AR-TomasNeural",   # 🇦🇷 EL GRACIOSO: Voz argentina tipo "Te Lo Resumo". Ideal para sarcasmo.
        "es-CO-GonzaloNeural", # 🇨🇴 EL PARCERO: Acento colombiano suave.
        "es-ES-AlvaroNeural",  # 🇪🇸 EL DOCUMENTAL: Español de España, suena muy serio y técnico.
        "es-VE-SebastianNeural" # 🇻🇪 EL PANA: Acento venezolano natural.
    ]
    
    # Elegimos una al azar para variar
    voz_elegida = random.choice(voces_virales)
    
    # PEQUEÑO TRUCO: Si la IA detecta "che" o "boludo" en el texto, forzamos la argentina
    if "che" in texto.lower() or "boludo" in texto.lower():
        voz_elegida = "es-AR-TomasNeural"
    
    print(f"🔊 Generando voz con: {voz_elegida}...")
    
    # Ajustamos la velocidad (+10% para que sea más dinámico como en TikTok)
    communicate = edge_tts.Communicate(texto, voz_elegida, rate="+10%")
    await communicate.save(archivo_salida)

def crear_audio_voz(texto_voz):
    try:
        output_file = "voz_temp.mp3"
        asyncio.run(generar_audio_edge_async(texto_voz, output_file))
        return output_file
    except Exception as e:
        print(f"⚠️ Error generando voz Edge: {e}")
        return None

def generar_archivo_txt(texto_video, texto_voz, caption_instagram, caption_shorts):
    print("📝 Guardando datos.txt...")
    with open(OUTPUT_TXT, "w", encoding="utf-8") as f:
        f.write("--- INSTAGRAM REELS (Copiar en la Descripción) ---\n")
        f.write(f"{caption_instagram}\n\n")
        f.write("--- YOUTUBE SHORTS (Copiar en el Título) ---\n")
        f.write(f"{caption_shorts}\n\n")
        f.write("-" * 30 + "\n")
        f.write(f"--- REFERENCIA (Texto en video) ---\n{texto_video}\n")
        f.write(f"--- REFERENCIA (Voz) ---\n{texto_voz}")

# --- NÚCLEO DE EDICIÓN ---
def editar_video(video_path, audio_voz_path, texto_overlay):
    print("🎬 Editando video...")
    clips_to_close = [] 
    
    try:
        clip = VideoFileClip(video_path)
        clips_to_close.append(clip)
        
        duracion = 10.0
        voz = None
        
        if audio_voz_path and os.path.exists(audio_voz_path):
            voz = AudioFileClip(audio_voz_path)
            clips_to_close.append(voz)
            duracion = voz.duration + 1.0 
        
        if clip.duration > duracion:
            start = random.uniform(0, clip.duration - duracion)
            clip = clip.subclip(start, start + duracion)
        else:
            clip = clip.loop(duration=duracion)
        
        clip = clip.resize(newsize=(1080, 1920))
        sonidos = []

        if os.path.exists(CARPETA_MUSICA):
            musica_path = seleccionar_archivo_random(CARPETA_MUSICA, ('.mp3', '.wav'))
            if musica_path:
                print(f"🎵 Música: {os.path.basename(musica_path)}")
                try:
                    musica = AudioFileClip(musica_path)
                    clips_to_close.append(musica)
                    
                    if musica.duration > duracion:
                        max_start = musica.duration - duracion
                        start_min = 0
                        if max_start > 15: start_min = 10 
                        start_music = random.uniform(start_min, max_start)
                        print(f"   ✂️ Cortando música desde el segundo: {int(start_music)}")
                        musica = musica.subclip(start_music, start_music + duracion)
                    else:
                        musica = musica.loop(duration=duracion)
                    
                    print("   🎚️ Normalizando música...")
                    musica = musica.fx(afx.audio_normalize)
                    sonidos.append(musica.volumex(0.15)) 
                except Exception as e: print(f"⚠️ Error música: {e}")

        if voz: 
            voz = voz.fx(afx.audio_normalize)
            sonidos.append(voz.volumex(0.90))

        if sonidos: clip = clip.set_audio(CompositeAudioClip(sonidos))

        # --- TEXTO CÓMIC ---
        video_final = clip
        try:
            txt_clip = TextClip(texto_overlay.upper(), fontsize=65, color='white', font='Impact', stroke_color='black', stroke_width=2, method='caption', size=(950, None), align='center')
            txt_bg = txt_clip.on_color(size=(txt_clip.w + 40, txt_clip.h + 20), color=(50, 50, 50), pos='center', col_opacity=0.7)
            txt_bg = txt_bg.set_position(('center', 175)).set_duration(duracion)
            
            video_final = CompositeVideoClip([clip, txt_bg])
            clips_to_close.append(video_final)
        except Exception as e:
            print(f"⚠️ ERROR TEXTO: {e}")

        print("🚀 Renderizando (GPU)...")
        try:
            video_final.write_videofile(OUTPUT_VIDEO, codec='h264_nvenc', audio_codec='aac', fps=30, preset='p6', ffmpeg_params=['-pix_fmt', 'yuv420p'], logger="bar")
        except:
            print("⚠️ GPU falló, usando CPU...")
            video_final.write_videofile(OUTPUT_VIDEO, codec='libx264', audio_codec='aac', fps=24, preset='ultrafast', logger="bar")
        
    except Exception as e:
        print(f"❌ Error crítico: {e}")
    finally:
        print("🧹 Limpiando...")
        for c in clips_to_close:
            try: c.close()
            except: pass
        if audio_voz_path and os.path.exists(audio_voz_path):
            try: os.remove(audio_voz_path)
            except: pass

if __name__ == "__main__":
    try:
        v_path = seleccionar_archivo_random(CARPETA_VIDEOS, ('.mp4', '.mov', '.mkv'))
        if not v_path: raise Exception("Faltan videos.")
        
        txt, voz, caption, shorts = obtener_datos_gemini()
        if txt != "MODO OFFLINE":
            generar_archivo_txt(txt, voz, caption, shorts)
            a_path = crear_audio_voz(voz)
            editar_video(v_path, a_path, txt)
            print(f"\n✨ ¡LISTO! -> {OUTPUT_VIDEO}")
        else: print("⚠️ Error IA.")
    except Exception as e: print(f"\n❌ Error: {e}")