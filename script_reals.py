import os
import random
import time
import google.generativeai as genai
from dotenv import load_dotenv
# --- PARCHE DE COMPATIBILIDAD (Pillow) ---
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS
# -----------------------------------------

from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, AudioFileClip, CompositeAudioClip
from moviepy.config import change_settings
from gtts import gTTS

# --- 1. CONFIGURACIÓN DE IMAGEMAGICK ---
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
# ------------------------------------

# --- 2. TUS DATOS ---
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

CARPETA_VIDEOS = "./videos"      
MUSICA_FONDO = "musica.mp3"      
OUTPUT_VIDEO = "reel_final.mp4"
OUTPUT_TXT = "datos.txt"

genai.configure(api_key=API_KEY)

def seleccionar_video():
    if not os.path.exists(CARPETA_VIDEOS): os.makedirs(CARPETA_VIDEOS)
    archivos = [f for f in os.listdir(CARPETA_VIDEOS) if f.lower().endswith(('.mp4', '.mov', '.mkv'))]
    if not archivos: raise Exception(f"❌ La carpeta '{CARPETA_VIDEOS}' está vacía.")
    
    video_path = os.path.join(CARPETA_VIDEOS, random.choice(archivos))
    print(f"🎞️ Video seleccionado: {video_path}")
    return video_path

def obtener_datos_gemini():
    lista_modelos = ['gemini-flash-latest', 'gemini-1.5-flash', 'gemini-2.0-flash-lite-preview-02-05']
    
    # --- PROMPT ESTRATÉGICO (5 HASHTAGS) ---
    prompt = """
    Eres un ingeniero experto en motos y estratega de Instagram.
    Genera contenido para un Reel viral.
    
    Formato estricto (3 líneas):
    TEXTO: [Dato técnico impactante, máximo 7 palabras, mayúsculas, SIN EMOJIS]
    VOZ: [Explicación clara de 2 frases para leer en voz alta]
    CAPTION: [Pregunta para generar comentarios + EXACTAMENTE 5 HASHTAGS ESTRATÉGICOS (Ej: #motos #tech ...)]
    """
    # ---------------------------------------

    for nombre_modelo in lista_modelos:
        print(f"🤖 Probando IA: {nombre_modelo}...")
        try:
            model = genai.GenerativeModel(nombre_modelo)
            response = model.generate_content(prompt)
            lines = response.text.split('\n')
            
            texto = "INGENIERÍA MOTO"
            voz = "Las motos son geniales."
            caption = "¿Qué opinas? #motos"
            
            for line in lines:
                if "TEXTO:" in line: texto = line.replace("TEXTO:", "").strip()
                if "VOZ:" in line: voz = line.replace("VOZ:", "").strip()
                if "CAPTION:" in line: caption = line.replace("CAPTION:", "").strip()
                
            return texto, voz, caption
        except:
            time.sleep(1)
            
    return "MODO OFFLINE", "Hoy rodamos sin conexión.", "Sin descripción #offline"

def crear_audio_voz(texto_voz):
    print("🔊 Generando voz...")
    try:
        tts = gTTS(text=texto_voz, lang='es-us')
        tts.save("voz_temp.mp3")
        return "voz_temp.mp3"
    except: return None

def generar_archivo_txt(texto_video, texto_voz, caption_instagram):
    """Crea el archivo datos.txt"""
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
    
    if clip.duration > duracion:
        start = random.uniform(0, clip.duration - duracion)
        clip = clip.subclip(start, start + duracion)
    else:
        clip = clip.loop(duration=duracion)
        
    # Full Screen 1080x1920 (Visión completa)
    clip = clip.resize(newsize=(1080, 1920))

    sonidos = []
    if os.path.exists(MUSICA_FONDO):
        try:
            musica = AudioFileClip(MUSICA_FONDO)
            if musica.duration < duracion: musica = musica.loop(duration=duracion)
            else: musica = musica.subclip(0, duracion)
            sonidos.append(musica.volumex(0.1))
        except: pass

    if voz: sonidos.append(voz.volumex(1.5))
    if sonidos: clip = clip.set_audio(CompositeAudioClip(sonidos))

    video_final = clip
    try:
        # Texto arriba (Padding 75px)
        txt_clip = TextClip(texto_overlay.upper(), fontsize=55, color='white', font='Arial', method='caption', size=(900, None))
        txt_clip = txt_clip.set_position(('center', 75)).set_duration(duracion)
        
        txt_bg = txt_clip.on_color(size=(txt_clip.w + 30, txt_clip.h + 30), color=(0,0,0), pos='center', col_opacity=0.6)
        txt_bg = txt_bg.set_position(('center', 75)).set_duration(duracion)
        
        video_final = CompositeVideoClip([clip, txt_bg])
        print("✅ Texto añadido correctamente.")
    except Exception as e:
        print(f"⚠️ ERROR TEXTO: {e}")

    print("🚀 Iniciando Motores (NVIDIA NVENC)...")
    try:
        video_final.write_videofile(
            OUTPUT_VIDEO, 
            codec='h264_nvenc',
            audio_codec='aac', 
            fps=30,
            preset='p6',
            ffmpeg_params=['-pix_fmt', 'yuv420p'], 
            logger="bar"
        )
        print("⚡ ¡Renderizado por GPU exitoso!")
    except Exception as e:
        print(f"⚠️ GPU falló. Usando CPU...")
        video_final.write_videofile(
            OUTPUT_VIDEO, 
            codec='libx264', 
            audio_codec='aac', 
            fps=24, 
            preset='ultrafast', 
            ffmpeg_params=['-pix_fmt', 'yuv420p'], 
            logger="bar"
        )
    
    clip.close()
    video_final.close()
    if audio_voz_path and os.path.exists(audio_voz_path): 
        try: os.remove(audio_voz_path)
        except: pass

if __name__ == "__main__":
    try:
        v_path = seleccionar_video()
        txt, voz, caption = obtener_datos_gemini()
        
        print(f"   (IA): {txt}")
        
        generar_archivo_txt(txt, voz, caption)
        a_path = crear_audio_voz(voz)
        editar_video(v_path, a_path, txt)
        
        print(f"\n✨ ¡TODO LISTO!")
        print(f"   🎥 Video: {os.path.abspath(OUTPUT_VIDEO)}")
        print(f"   📝 Datos: {os.path.abspath(OUTPUT_TXT)}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")