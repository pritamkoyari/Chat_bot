# AI Chatbot

An object-oriented AI chatbot with conversation history, token usage tracking, and a Streamlit web interface.

## Setup

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Create a `.env` file and add a Groq API key:

```env
OPENAI_API_KEY=your_new_api_key
```

4. Start the web app:

```powershell
streamlit run app.py
```

Open the local URL shown in the terminal.

## Terminal mode

```powershell
python chat_bot.py
```

Type `exit` or `quit` to stop.

## Security

Never commit `.env` or share API keys. If a key has been exposed, rotate it in the provider dashboard before reuse.
