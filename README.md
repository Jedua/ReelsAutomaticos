# 🎬 Generador Automático de Reels con IA (Python + Gemini + GPU)

Este proyecto automatiza la creación de videos verticales para Instagram Reels, TikTok o Shorts. Utiliza inteligencia artificial (**Google Gemini**) para generar datos curiosos técnicos sobre motos e ingeniería, **gTTS** para la voz en off, y **MoviePy** para la edición de video acelerada por hardware (**NVIDIA RTX**).

## 🚀 Características

* **Selección Aleatoria:** Elige un clip al azar de tu carpeta de videos.
* **Cerebro IA:** Usa `Gemini 1.5/2.0` para crear guiones únicos, datos curiosos y descripciones optimizadas para SEO.
* **Edición Automática:**
    * Recorte inteligente a formato vertical (9:16).
    * Superposición de texto con fondo semitransparente.
    * Mezcla de música de fondo (con "ducking" automático) y voz en off.
* **Renderizado Ultra Rápido:** Soporte para **NVIDIA NVENC** (`h264_nvenc`) para renderizar en segundos usando tu GPU (RTX 4070 Super o similar).
* **Generador de Metadata:** Crea un archivo `datos.txt` con el *caption* y hashtags listos para copiar y pegar.
* **Seguridad:** Uso de variables de entorno (`.env`) para proteger tu API Key.

## 🛠️ Requisitos Previos

1.  **Python 3.10+** instalado.
2.  **ImageMagick** (Para generar el texto en el video).
    * *Importante:* Durante la instalación en Windows, marcar la casilla **"Install legacy utilities (e.g. convert)"**.
3.  **FFmpeg** (Generalmente se instala con MoviePy, pero es necesario para el renderizado).
4.  Una **API Key de Google Gemini** (Gratuita).
5.  *(Opcional pero recomendado)* Tarjeta gráfica NVIDIA para aceleración por hardware.

## 📦 Instalación

1.  **Clona el repositorio:**
    ```bash
    git clone [https://github.com/Jedua/ReelsAutomaticos.git](https://github.com/Jedua/ReelsAutomaticos.git)
    cd ReelsAutomaticos
    ```

2.  **Instala las dependencias:**
    ```bash
    pip install moviepy==1.0.3 google-generativeai gTTS python-dotenv pillow
    ```

3.  **Configura tus credenciales:**
    * Crea un archivo llamado `.env` en la raíz del proyecto.
    * Pega tu API Key de Gemini dentro:
        ```env
        GEMINI_API_KEY=tu_clave_secreta_aqui_sin_comillas
        ```

## 📂 Estructura de Carpetas

Asegúrate de tener esta estructura antes de ejecutar:

```text
ReelsAutomaticos/
├── videos/             <-- ¡Pon tus videos MP4 aquí!
├── musica.mp3          <-- Tu canción de fondo
├── .env                <-- Tu llave secreta (NO subir a GitHub)
├── .gitignore          <-- Configuración para ignorar archivos basura
├── script_reals.py     <-- El código principal
└── README.md           <-- Este archivo