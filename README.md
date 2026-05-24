# ReelBot 🎬

> **Agentic Instagram Reel automation pipeline built for [@dave_dits](https://instagram.com/dave_dits)**
> Phase 1 — Single-user automation | Phase 2 — Multi-tenant SaaS

---

## What It Does

ReelBot runs a fully automated 4-step pipeline every day:

1. **Trend Scraper** — Pulls hot Reddit posts from your chosen subreddits and uses Claude AI to pick the 3 best meme topics for your niche
2. **Script Writer** — Claude writes a full reel script (hook → build → punchline), voiceover text, and Instagram caption with hashtags
3. **Video Editor** — Downloads stock footage from Pexels, generates voiceover via OpenAI TTS, assembles the reel with watermark + burned-in captions using MoviePy + Whisper
4. **Scheduler** — Saves the finished reel to `outputs/` ready for posting (auto-posting in Phase 2)

---

## Project Structure

```
reelbot/
├── agents/
│   ├── trend_scraper.py    # Agent 1 — Reddit scrape + Claude topic picker
│   ├── script_writer.py    # Agent 2 — Claude reel script + caption generator
│   ├── video_editor.py     # Agent 3 — MoviePy reel assembler
│   └── scheduler.py        # Agent 4 — output saver + future post scheduler
├── clients/
│   ├── dave_dits.json      # Owner config (Phase 1)
│   └── client_template.json
├── billing/
│   ├── plans.py            # Subscription plan definitions (Phase 2 stubs)
│   └── subscription.py     # Subscription status checker (Phase 2 stubs)
├── utils/
│   └── helpers.py          # Shared utilities
├── outputs/                # Generated reels (gitignored)
├── assets/                 # Watermark logo, music, etc.
├── dashboard.py            # Streamlit UI dashboard
├── pipeline.py             # Master runner
├── requirements.txt
├── .env                    # API keys (NEVER commit)
└── README.md
```

---

## Setup

### 1. Clone & create virtual environment
```bash
git clone <your-repo-url>
cd reelbot
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Fill in your `.env`
```bash
cp .env .env.example  # back up the template
# Then open .env and fill in all API keys
```

You need accounts / API keys for:
| Service | Get Key |
|---------|---------|
| **Anthropic** (Claude) | [console.anthropic.com](https://console.anthropic.com) |
| **Reddit** (PRAW) | [reddit.com/prefs/apps](https://reddit.com/prefs/apps) |
| **OpenAI** (Whisper + TTS) | [platform.openai.com](https://platform.openai.com) |
| **Pexels** (stock footage) | [pexels.com/api](https://www.pexels.com/api/) |

### 4. Add your watermark
Place your logo at `assets/dave_dits_logo.png` (PNG with transparent background recommended).

---

## Running the Pipeline

### Full pipeline (single run)
```bash
python pipeline.py --client dave_dits
```

### Dry run (no API calls for video upload — saves to outputs/ only)
```bash
python pipeline.py --client dave_dits --dry-run
```

### Streamlit dashboard
```bash
streamlit run dashboard.py
```
Open [http://localhost:8501](http://localhost:8501)

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Claude API key |
| `REDDIT_CLIENT_ID` | Reddit app Client ID |
| `REDDIT_CLIENT_SECRET` | Reddit app Client Secret |
| `REDDIT_USER_AGENT` | Your app's user agent string |
| `OPENAI_API_KEY` | OpenAI API key (Whisper + TTS) |
| `PEXELS_API_KEY` | Pexels free API key |
| `DAVE_DITS_IG_TOKEN` | Instagram long-lived token (Phase 2) |

---

## Tech Stack

| Layer | Tool |
|-------|------|
| AI — scripting + topic picking | Anthropic Claude (`claude-sonnet-4-20250514`) |
| AI — captions + voiceover | OpenAI Whisper + TTS |
| Reddit scraping | PRAW |
| Stock footage | Pexels API |
| Video assembly | MoviePy |
| Dashboard | Streamlit |
| Scheduling | Python `schedule` |

---

## Roadmap

- **Phase 1** ✅ Single-user (dave_dits) automation pipeline
- **Phase 2** 🔜 Multi-tenant SaaS with Razorpay subscriptions
- **Phase 2** 🔜 Auto-posting via Meta Graph API
- **Phase 2** 🔜 Analytics dashboard (reach, views, engagement)

---

*Built by [@dave_dits](https://instagram.com/dave_dits) | ReelBot v0.1*
