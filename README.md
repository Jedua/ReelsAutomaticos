# 🏍️ AI Moto-Reel Generator (Viral Edition)

Este bot automatiza la creación de contenido para Instagram Reels y YouTube Shorts. Transforma clips de video crudos en piezas virales editadas con:
* **Guiones de IA** (Ingeniero vs. Biker Sarcástico).
* **Voces Neurales Ultra-Realistas** (Las famosas voces de TikTok/Reels).
* **Edición Dinámica** (Música, texto estilo cómic y efectos).

## 🚀 Novedades (v2.0)

* 🎙️ **Voces Virales:** Ya no suena robótico. Ahora usa el motor de Microsoft Edge (gratis) para voces como:
    * 🇲🇽 **Jorge** (El clásico narrador).
    * 🇦🇷 **Tomás** (Estilo "Te Lo Resumo").
    * 🇪🇸 **Álvaro** (Documental serio).
* 🧠 **Inteligencia Contextual:** Si el guion tiene modismos (ej. "Che"), el script cambia automáticamente el acento.
* 📱 **Multi-Plataforma:** Genera automáticamente:
    * `Caption` largo con hashtags para Instagram.
    * `Título` clickbait corto para YouTube Shorts.
* 🎨 **Estilo Visual:** Texto fuente `Impact` con borde negro, estilo meme/cómic.

## 📋 Requisitos

1.  **Python 3.10+**
2.  **ImageMagick** (Para renderizar texto).
3.  **FFmpeg** (Instalado vía MoviePy).
4.  **API Key de Google Gemini**.

## 🛠️ Instalación

1.  **Clonar repositorio:**
    ```bash
    git clone <tu-repo>
    cd instagram-bot
    ```

2.  **Instalar dependencias (Nuevas):**
    Es importante instalar `edge-tts` y `aiofiles` si no los tienes.
    ```bash
    pip install moviepy edge-tts google-generativeai python-dotenv requests gTTS
    ```

3.  **Configurar entorno:**
    Crea un archivo `.env` y pega tu clave:
    ```ini
    GEMINI_API_KEY=AIzaSy...TuClaveAqui
    ```

## 📂 Estructura de Archivos

```text
/proyecto
  ├── .env                 # API Key (No subir a Git)
  ├── script_reals.py      # Script principal
  ├── /videos              # Carpeta con clips de moto (.mp4)
  ├── /musica              # Carpeta con canciones (.mp3)
  ├── datos.txt            # Salida de texto (Caption/Título)
  └── reel_final.mp4       # Video renderizado final