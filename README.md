# 🏍️ AI Moto-Reel Generator

Este proyecto es una herramienta de automatización escrita en Python que genera **Instagram Reels** completos a partir de clips de video sin editar.

Utiliza Inteligencia Artificial (**Google Gemini**) para generar datos curiosos técnicos, crea una voz en off (**TTS**) y edita el video automáticamente mezclando música de fondo y superponiendo texto.

## 🚀 Características

* **Cerebro IA:** Conecta con la API de Gemini para crear guiones únicos, datos curiosos y captions con hashtags estratégicos.
* **Edición Automática:** Usa `MoviePy` para recortar, redimensionar a formato vertical (9:16) y componer el video.
* **Audio Inteligente:**
    * Selección aleatoria de música de fondo.
    * **Random Start:** Elige un fragmento aleatorio de la canción (no siempre el principio).
    * **Mezcla (Mixing):** Ajuste automático de volúmenes (Voz 40% / Música 60%).
* **Renderizado Híbrido:** Intenta usar aceleración por GPU (NVIDIA NVENC) y cambia automáticamente a CPU si falla.
* **Gestión de Archivos:** Selecciona clips de video y pistas de audio al azar de carpetas locales.

## 📋 Requisitos Previos

1.  **Python 3.10+**
2.  **ImageMagick** (Necesario para escribir texto sobre el video).
    * [Descargar para Windows](https://imagemagick.org/script/download.php#windows) (Asegúrate de marcar "Install legacy utilities (convert.exe)" durante la instalación).
3.  **API Key de Google Gemini** (Gratuita en Google AI Studio).

## 🛠️ Instalación

1.  Clona el repositorio:
    ```bash
    git clone <tu-repo-url>
    cd instagram-bot
    ```

2.  Instala las dependencias:
    ```bash
    pip install moviepy gTTS google-generativeai python-dotenv requests
    ```

3.  Configura tus variables de entorno:
    Crea un archivo `.env` en la raíz y añade tu clave:
    ```ini
    GEMINI_API_KEY=AIzaSyTuClaveSecretaAqui...
    ```

## 📂 Estructura de Carpetas

El script espera la siguiente estructura para funcionar:

```text
/proyecto
  ├── .env                 # Tu API Key (NO COMPARTIR)
  ├── script_reals.py      # El código principal
  ├── /videos              # Pon aquí tus clips de la GoPro/Moto (.mp4)
  ├── /musica              # Pon aquí tus canciones (.mp3)
  └── datos.txt            # (Output) Aquí se guarda el caption generado