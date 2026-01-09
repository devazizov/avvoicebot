# 🎧 Voice Converter Bot

Telegram bot converts **Video** and **Audio** files into **Voice Messages**. 
Supports direct files and forwarded messages.

## 🚀 Local Run

**Requirements:** Python 3.10+, FFmpeg.

1.  **Install:**
    ```bash
    pip install -r requirements.txt
    ```
2.  **Config:**
    Create `.env` file:
    ```env
    BOT_TOKEN=your_token_here
    ```
3.  **Start:**
    ```bash
    python main.py
    ```

## 🐳 Docker & Hosting (Render/Koyeb)

Ready for deployment.

1.  **Build:**
    ```bash
    docker build -t voicebot .
    ```
2.  **Run:**
    ```bash
    docker run --env-file .env voicebot
    ```
