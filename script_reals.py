import os
import random
import time
import warnings
from dotenv import load_dotenv

# --- 1. SILENCIAR ADVERTENCIAS ---
warnings.filterwarnings("ignore")
os.environ["GRPC_VERBOSITY"] = "ERROR"
os.environ["GLOG_minloglevel"] = "2"

# --- 2. PARCHE ANTI-ZOMBIE (Para que no falle al cerrar) ---
from moviepy.audio.io.AudioFileClip import AudioFileClip
def monkey_patch_close_proc(self):
    try:
        if self.proc:
            self.proc.terminate()
            self.proc = None
    except Exception: pass
from moviepy.audio.io.readers import FFMPEG_AudioReader
FFMPEG_AudioReader.close_proc = monkey_patch_close_proc
# -----------------------------------------------------------

# --- PARCHE DE COMPATIBILIDAD (Pillow) ---
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS
# -----------------------------------------

from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, CompositeAudioClip
# IMPORTANTE: Importamos la función de efectos de audio
import moviepy.audio.fx.all as afx 
from moviepy.config import change_settings
from gtts import gTTS
import google.generativeai as genai

# --- 3. CONFIGURACIÓN DE IMAGEMAGICK ---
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

# CONFIGURACIÓN DE LA IA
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
        texto = "MOTO TECH"; voz = "Las motos son increíbles."; caption = "#motos"
        for line in lines:
            if "TEXTO:" in line: texto = line.replace("TEXTO:", "").strip()
            if "VOZ:" in line: voz = line.replace("VOZ:", "").strip()
            if "CAPTION:" in line: caption = line.replace("CAPTION:", "").strip()
        print("   ✅ ¡Guion generado!", texto)
        return texto, voz, caption
    except Exception as e:
        print(f"   ❌ Error IA: {e}")
        return "MODO OFFLINE", "Hoy rodamos sin conexión.", "#offline"

def crear_audio_voz(texto_voz):
    print("🔊 Generando voz...")
    try:
        tts = gTTS(text=texto_voz, lang='es-us')
        tts.save("voz_temp.mp3")
        return "voz_temp.mp3"
    except: return None

def generar_archivo_txt(texto_video, texto_voz, caption_instagram):
    with open(OUTPUT_TXT, "w", encoding="utf-8") as f:
        f.write(f"TEXTO: {texto_video}\nVOZ: {texto_voz}\nCAPTION: {caption_instagram}")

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
        
        # Recorte de Video
        if clip.duration > duracion:
            start = random.uniform(0, clip.duration - duracion)
            clip = clip.subclip(start, start + duracion)
        else:
            clip = clip.loop(duration=duracion)
        
        clip = clip.resize(newsize=(1080, 1920))
        sonidos = []

        # --- MÚSICA (NORMALIZADA Y RANDOM START) ---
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
                
                # --- ESTABILIZACIÓN DE AUDIO (EL CAMBIO CLAVE) ---
                print("   🎚️ Estabilizando volumen de música (Normalizando)...")
                musica = musica.fx(afx.audio_normalize)  # 1. Llevar al máximo nivel
                sonidos.append(musica.volumex(0.15))     # 2. Bajar al 60% exacto
                
            except Exception as e: print(f"⚠️ Error música: {e}")

        # --- VOZ (NORMALIZADA) ---
        if voz: 
            # Normalizamos también la voz para que siempre se escuche igual de clara
            voz = voz.fx(afx.audio_normalize) 
            sonidos.append(voz.volumex(0.90))

        if sonidos: clip = clip.set_audio(CompositeAudioClip(sonidos))

        # --- TEXTO ---
        video_final = clip
        try:
            txt_clip = TextClip(texto_overlay.upper(), fontsize=55, color='white', font='Arial', method='caption', size=(900, None))
            txt_clip = txt_clip.set_position(('center', 175)).set_duration(duracion)
            
            txt_bg = txt_clip.on_color(size=(txt_clip.w + 30, txt_clip.h + 30), color=(0,0,0), pos='center', col_opacity=0.6)
            txt_bg = txt_bg.set_position(('center', 175)).set_duration(duracion)
            
            video_final = CompositeVideoClip([clip, txt_bg])
            clips_to_close.append(video_final)
        except: pass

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
        
        txt, voz, caption = obtener_datos_gemini()
        if txt != "MODO OFFLINE":
            generar_archivo_txt(txt, voz, caption)
            a_path = crear_audio_voz(voz)
            editar_video(v_path, a_path, txt)
            print(f"\n✨ ¡LISTO! -> {OUTPUT_VIDEO}")
        else: print("⚠️ Error IA.")
    except Exception as e: print(f"\n❌ Error: {e}")