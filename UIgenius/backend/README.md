# 🤖 UIgenius

**AI-powered UI generator that converts natural language descriptions into complete, production-ready HTML websites — instantly.**

Built with Flask, Google Gemini, and OpenRouter, UIgenius lets you describe any website in plain English and get back a fully functional, styled, responsive HTML page with real images, animations, and proper structure.

---

## ✨ Features

- **Natural Language to Website** — Describe a restaurant, SaaS product, gym, portfolio, or any business and get a full HTML site back in seconds
- **Multi-Provider LLM Support** — Switch between Google Gemini (2.5 Flash / Pro) and OpenRouter models (LLaMA, DeepSeek, GLM) from the UI
- **Live Preview** — Instantly preview the generated website in a sandboxed iframe without leaving the app
- **Context-Aware Image Selection** — Automatically picks business-appropriate Unsplash images (restaurant food, office environments, gym equipment, etc.)
- **Adjustable Temperature** — Control creativity vs. consistency of the generated output
- **Chat History** — All generations are kept in the session with copy-to-clipboard support
- **Clean HTML Extraction** — Strips markdown fences and wraps partial HTML into valid documents automatically

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, Flask |
| LLM Providers | Google Gemini API (2.5 Flash / Pro), OpenRouter API |
| Frontend | Vanilla HTML, CSS, JavaScript |
| Environment | python-dotenv |
| Server | Werkzeug (dev), WSGI-compatible (prod) |

---

## 📁 Project Structure

```
UIgenius/
└── backend/
    ├── app/
    │   ├── __init__.py           # Flask app factory
    │   ├── config.py             # Environment-based config
    │   ├── utils.py              # Shared utilities
    │   ├── llm_adapters/
    │   │   ├── gemini_adapter.py     # Gemini API integration
    │   │   └── openrouter_adapters.py # OpenRouter API integration
    │   ├── routes/
    │   │   └── chat.py           # Core routes: /chat, /preview, /settings
    │   ├── static/
    │   │   ├── script.js         # Frontend logic (chat, preview, copy)
    │   │   └── styles.css        # UI styling
    │   └── templates/
    │       ├── chat.html         # Main chat interface
    │       ├── preview.html      # Website preview sandbox
    │       └── settings.html     # Provider/API key settings
    ├── .env                      # API keys (not committed)
    ├── requirements.txt
    ├── wsgi.py                   # WSGI entry point
    └── test_gemini.py            # Gemini API smoke test
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- A [Google Gemini API key](https://aistudio.google.com/app/apikey) (free tier available)
- Optionally, an [OpenRouter API key](https://openrouter.ai) for alternative models

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/UIgenius.git
cd UIgenius/backend

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env and add your API keys (see below)

# 5. Run the app
python wsgi.py
```

The app will be available at `http://localhost:5000`.

### Environment Variables

Create a `.env` file in the `backend/` directory:

```env
GEMINI_API_KEY=your_gemini_api_key_here
DEFAULT_LLM_PROVIDER=gemini

# Optional — only needed for OpenRouter models
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

---

## 💡 Usage

1. Open `http://localhost:5000` in your browser
2. Select a model and provider from the dropdowns
3. Type a description in the chat box, for example:
   - *"Create a modern restaurant website for a Pakistani fine dining place called Lahori Nights"*
   - *"Build a SaaS landing page for an AI-powered HR tool with pricing section"*
   - *"Make a personal portfolio for a Full Stack AI Engineer"*
4. Click **Generate UI**
5. Once the HTML appears, click **💻 Open Preview** to see the rendered website
6. Copy the HTML code directly from the chat for use in your own project

---

## 🔌 Supported Models

| Provider | Model | Notes |
|----------|-------|-------|
| Gemini | `gemini-2.5-flash` | Fast, default |
| Gemini | `gemini-2.5-pro` | Higher quality |
| OpenRouter | LLaMA 3.2 11B | Free tier |
| OpenRouter | DeepSeek Chat v3 | Free tier |
| OpenRouter | GLM 4.5 Air | Free tier |

---

## 🏗️ How It Works

```
User Prompt
    ↓
Prompt Enrichment (business context detection + image hints)
    ↓
LLM API Call (Gemini or OpenRouter)
    ↓
HTML Extraction & Cleanup (strip markdown, validate structure)
    ↓
Chat Display + Preview Link
    ↓
Sandboxed iframe Preview
```

The system prompt instructs the LLM to produce complete, self-contained single-file HTML with embedded CSS and JavaScript, semantic structure, responsive design, Google Fonts, and contextually relevant Unsplash images.

---

## 📸 Screenshots

> _Add screenshots of the chat UI and a preview output here_

---

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you'd like to change.

---

## 📄 License

[MIT](LICENSE)

---

## 👤 Author

**Zubair** — Junior AI Engineer  
[GitHub](https://github.com/YOUR_USERNAME) · [LinkedIn](https://linkedin.com/in/YOUR_PROFILE)
