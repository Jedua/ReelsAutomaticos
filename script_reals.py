import os
import random
import time
import warnings
from dotenv import load_dotenv

# --- 1. SILENCIAR ADVERTENCIAS ---
warnings.filterwarnings("ignore")
os.environ["GRPC_VERBOSITY"] = "ERROR"
os.environ["GLOG_minloglevel"] = "2"

# --- PARCHE DE COMPATIBILIDAD (Pillow) ---
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS
# -----------------------------------------

from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, AudioFileClip, CompositeAudioClip
from moviepy.config import change_settings
from gtts import gTTS

# --- IMPORTAMOS LA LIBRERÍA DE IA ---
import google.generativeai as genai

# --- 2. CONFIGURACIÓN DE IMAGEMAGICK ---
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

# --- 3. TUS DATOS ---
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

CARPETA_VIDEOS = "./videos"      
CARPETA_MUSICA = "./musica"
OUTPUT_VIDEO = "reel_final.mp4"
OUTPUT_TXT = "datos.txt"

if not API_KEY:
    print("❌ ERROR: No se encontró la GEMINI_API_KEY en el archivo .env")
    exit()

# CONFIGURACIÓN DE LA IA
genai.configure(api_key=API_KEY)

# --- FUNCIÓN PARA ELEGIR ARCHIVOS AL AZAR ---
def seleccionar_archivo_random(carpeta, extensiones):
    if not os.path.exists(carpeta): 
        os.makedirs(carpeta)
        return None
    archivos = [f for f in os.listdir(carpeta) if f.lower().endswith(extensiones)]
    if not archivos: return None
    return os.path.join(carpeta, random.choice(archivos))

# --- BUSCADOR INTELIGENTE DE MODELOS ---
def encontrar_mejor_modelo():
    print("🔎 Buscando el mejor modelo disponible en tu cuenta...")
    try:
        modelos = list(genai.list_models())
        modelos_generativos = [m for m in modelos if 'generateContent' in m.supported_generation_methods]
        
        # Prioridad: Flash -> Pro -> Cualquiera
        for m in modelos_generativos:
            if 'flash' in m.name and '1.5' in m.name: return m.name
        for m in modelos_generativos:
            if 'flash' in m.name: return m.name
        
        if modelos_generativos: return modelos_generativos[0].name
            
    except Exception as e:
        print(f"⚠️ Error listando modelos: {e}")
        
    return 'gemini-1.5-flash'

def obtener_datos_gemini():
    nombre_modelo = encontrar_mejor_modelo()
    print(f"🤖 Conectando con: {nombre_modelo}...")
    
    model = genai.GenerativeModel(nombre_modelo)
    
    prompt = """
    Eres un ingeniero experto en motos y estratega de Instagram.
    Genera contenido para un Reel viral.
    
    Formato estricto (3 líneas):
    TEXTO: [Dato técnico impactante, máximo 7 palabras, mayúsculas, SIN EMOJIS]
    VOZ: [Explicación clara de 2 frases para leer en voz alta]
    CAPTION: [Pregunta para generar comentarios + EXACTAMENTE 5 HASHTAGS ESTRATÉGICOS (Ej: #motos #tech ...)]
    """

    try:
        response = model.generate_content(prompt)
        lines = response.text.split('\n')
        texto = "MOTO TECH"
        voz = "Las motos son increíbles."
        caption = "Ingeniería pura #motos"
        
        for line in lines:
            if "TEXTO:" in line: texto = line.replace("TEXTO:", "").strip()
            if "VOZ:" in line: voz = line.replace("VOZ:", "").strip()
            if "CAPTION:" in line: caption = line.replace("CAPTION:", "").strip()
            
        print("   ✅ ¡Datos obtenidos con éxito!")
        return texto, voz, caption

    except Exception as e:
        print(f"   ❌ Error IA: {e}")
        return "MODO OFFLINE", "Hoy rodamos sin conexión.", "Sin descripción #offline"

def crear_audio_voz(texto_voz):
    print("🔊 Generando voz...")
    try:
        tts = gTTS(text=texto_voz, lang='es-us')
        tts.save("voz_temp.mp3")
        return "voz_temp.mp3"
    except: return None

def generar_archivo_txt(texto_video, texto_voz, caption_instagram):
    print("📝 Generando archivo de datos...")
    with open(OUTPUT_TXT, "w", encoding="utf-8") as f:
        f.write("--- INFORMACIÓN PARA SUBIR A INSTAGRAM ---\n\n")
        f.write(f"📌 TEXTO EN PANTALLA (OVERLAY):\n{texto_video}\n\n")
        f.write(f"🗣️ GUION DE VOZ:\n{texto_voz}\n\n")
        f.write("-" * 30 + "\n")
        f.write("📋 COPIAR ESTA DESCRIPCIÓN (CAPTION):\n")
        f.write("-" * 30 + "\n\n")
        f.write(caption_instagram)
        f.write("\n\n" + "-" * 30)

def editar_video(video_path, audio_voz_path, texto_overlay):
    print("🎬 Editando video...")
    clip = VideoFileClip(video_path)
    
    duracion = 10.0
    voz = None
    if audio_voz_path and os.path.exists(audio_voz_path):
        voz = AudioFileClip(audio_voz_path)
        duracion = voz.duration + 1.0 
    
    # Loop o Recorte aleatorio del VIDEO
    if clip.duration > duracion:
        start = random.uniform(0, clip.duration - duracion)
        clip = clip.subclip(start, start + duracion)
    else:
        clip = clip.loop(duration=duracion)
        
    clip = clip.resize(newsize=(1080, 1920))

    sonidos = []
    
    # --- MÚSICA ALEATORIA (TU NUEVA SOLICITUD) ---
    musica_path = seleccionar_archivo_random(CARPETA_MUSICA, ('.mp3', '.wav'))
    
    if musica_path:
        print(f"🎵 Música: {os.path.basename(musica_path)}")
        try:
            musica = AudioFileClip(musica_path)
            
            # --- AQUÍ ESTÁ EL CAMBIO MÁGICO ---
            if musica.duration > duracion:
                # Calculamos un punto de inicio aleatorio
                # Restamos 'duracion' para asegurar que la canción no se acabe antes de tiempo
                max_start = musica.duration - duracion
                start_music = random.uniform(0, max_start)
                
                print(f"   ✂️ Cortando música desde el segundo {int(start_music)}")
                musica = musica.subclip(start_music, start_music + duracion)
            else:
                # Si la canción es más corta que el video, la loopeamos
                musica = musica.loop(duration=duracion)
            # ----------------------------------
            
            # VOLUMEN MÚSICA: 60%
            sonidos.append(musica.volumex(0.60)) 
        except Exception as e:
            print(f"⚠️ Error cargando música: {e}")
    else:
        print("⚠️ No se encontró música en la carpeta ./musica")

    # VOLUMEN VOZ: 40%
    if voz: 
        sonidos.append(voz.volumex(0.40))

    if sonidos: clip = clip.set_audio(CompositeAudioClip(sonidos))

    video_final = clip
    try:
        # TEXTO EN POSICIÓN 175
        txt_clip = TextClip(texto_overlay.upper(), fontsize=55, color='white', font='Arial', method='caption', size=(900, None))
        txt_clip = txt_clip.set_position(('center', 175)).set_duration(duracion)
        
        txt_bg = txt_clip.on_color(size=(txt_clip.w + 30, txt_clip.h + 30), color=(0,0,0), pos='center', col_opacity=0.6)
        txt_bg = txt_bg.set_position(('center', 175)).set_duration(duracion)
        
        video_final = CompositeVideoClip([clip, txt_bg])
        print("✅ Texto añadido correctamente.")
    except Exception as e:
        print(f"⚠️ ERROR TEXTO: {e}")

    print("🚀 Iniciando Motores (NVIDIA NVENC)...")
    try:
        video_final.write_videofile(
            OUTPUT_VIDEO, codec='h264_nvenc', audio_codec='aac', fps=30, preset='p6',
            ffmpeg_params=['-pix_fmt', 'yuv420p'], logger="bar"
        )
    except:
        print(f"⚠️ GPU falló. Usando CPU...")
        video_final.write_videofile(
            OUTPUT_VIDEO, codec='libx264', audio_codec='aac', fps=24, preset='ultrafast', logger="bar"
        )
    
    # Limpieza
    clip.close()
    video_final.close()
    if voz: voz.close()
    if audio_voz_path and os.path.exists(audio_voz_path): os.remove(audio_voz_path)

if __name__ == "__main__":
    try:
        v_path = seleccionar_archivo_random(CARPETA_VIDEOS, ('.mp4', '.mov', '.mkv'))
        if not v_path: raise Exception("No hay videos en la carpeta ./videos")

        txt, voz, caption = obtener_datos_gemini()
        print(f"   (IA): {txt}")
        
        if txt != "MODO OFFLINE":
            generar_archivo_txt(txt, voz, caption)
            a_path = crear_audio_voz(voz)
            editar_video(v_path, a_path, txt)
            print(f"\n✨ ¡TODO LISTO! -> {OUTPUT_VIDEO}")
        else:
            print("⚠️ FALLO LA IA. Video cancelado.")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")