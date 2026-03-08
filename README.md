# 🥷 NewsNinja - Stealthy News & Reddit Audio Aggregator

Your personal news ninja that silently gathers headlines and Reddit reactions, synthesizes them using advanced AI, and delivers broadcast-quality audio briefings straight to your ears. *No scroll, just soul.*

---

## 📖 Table of Contents
- [What is NewsNinja?](#-what-is-newsninja)
- [Why NewsNinja?](#-why-newsninja)
- [How it Works: Detailed Architecture](#-how-it-works-detailed-architecture)
  - [High-Level Flow](#1-high-level-flow)
  - [Component Breakdown](#2-component-breakdown)
- [Features](#-features)
- [Prerequisites](#-prerequisites)
- [Quick Start](#-quick-start)
- [Project Structure](#-project-structure)
- [Technical Choices & "The Why"](#-technical-choices--the-why)

---

## 🎯 What is NewsNinja?

NewsNinja is an AI-powered aggregator and text-to-speech (TTS) tool designed to help you stay updated on any topic without having to doomscroll through news sites or Reddit. You simply input the topics you care about, and the system dynamically searches the web (Google News) and Reddit, extracts the most relevant information and latest discussions, synthesizes a professional broadcast script using Large Language Models (LLMs), and turns that script into an ad-free, distraction-free MP3 audio file.

---

## 🤔 Why NewsNinja?
1. **Time-Efficiency:** Reading multiple news sites and Reddit threads takes too much time. You can listen to NewsNinja's audio briefings while commuting or working.
2. **Context-Rich Insights:** Instead of just factual news, it adds community sentiment by analyzing real-world Reddit discussions and reactions.
3. **Paywall & Bot-Protection Bypassing:** Utilizing BrightData's proxy/unlocker tools to access content reliably.
4. **Professional Synthesis:** AI models (Anthropic's Claude) act as your personal editor, combining raw data into a narrative that sounds like a professional radio or TV broadcast.

---

## 🏗️ How it Works: Detailed Architecture

NewsNinja relies on a decoupled architecture, using **Streamlit** for a lightweight frontend and **FastAPI** for a robust, asynchronous backend. Scrapers gather data from disparate sources, feed it to a text-synthesizing AI, which then passes the script to a voice generation API.

### 1. High-Level Flow
1. **User Input:** The user provides topics (e.g., "Artificial Intelligence") in the Streamlit UI and selects data sources (News, Reddit, or Both).
2. **API Request:** Streamlit sends a POST request with the topics to the FastAPI backend (`/generate-news-audio`).
3. **Parallel Scraping:** 
   - **News Scraper:** Fetches URLs via Google News search, unlocks/scrapes pages using BrightData, and summarizes the top headlines via Anthropic Claude.
   - **Reddit Scraper:** Utilizes BrightData's Model Context Protocol (MCP) and an Anthropic React Agent to securely scrape and summarize the top Reddit threads from the last 14 days.
4. **Script Generation:** The combined News and Reddit summaries are injected into an overarching prompt. Claude-3-Opus evaluates the texts and generates a TTS-friendly "podcast" script.
5. **Audio Generation:** The generated script is sent to the ElevenLabs API (or alternatively gTTS), generating an MP3 file.
6. **Delivery:** FastAPI streams the MP3 back to the Streamlit UI, where the user can listen to it or download it.

### 2. Component Breakdown

#### A. Frontend (`frontend.py`)
- **Framework:** Streamlit
- **Role:** Handles user interaction. Allows users to add multiple topics, select their sources, and displays the final MP3 playback widget and download button.
- **Why Streamlit?** Allows for rapid UI prototyping, perfect for internal tools and AI demos.

#### B. Backend API (`backend.py`)
- **Framework:** FastAPI
- **Role:** The orchestrator. Exposes the `/generate-news-audio` endpoint. Resolves asynchronous requests to the scrapers and routes the synthesized text to the audio generator.
- **Why FastAPI?** Native async support makes it incredibly efficient for I/O bound tasks like making concurrent API calls to Anthropic, ElevenLabs, and BrightData.

#### C. Scraping Engine
- **News Scraper (`news_scraper.py`):**
  - Generates valid Google News links.
  - Passes them through BrightData Web Unlocker to prevent blocking.
  - Cleans HTML with BeautifulSoup.
  - Summarizes the extracted headlines individually using Anthropic.
  - **Resilience:** Uses `aiolimiter` and `tenacity` (retry logic) to respectfully scrape and manage API rate limits.
- **Reddit Scraper (`reddit_scraper.py`):**
  - Leverages **MCP (Model Context Protocol)** with BrightData `@brightdata/mcp` and `langchain_mcp_adapters`.
  - Instantiates a ReAct (Reasoning and Acting) AI agent (`claude-3-5-sonnet`) that dynamically searches Reddit, specifically filtering for posts newer than 2 weeks, and extracts public sentiment without being hindered by Reddit's strict scraping protections.

#### D. AI Synthesis & Text-to-Speech (`utils.py`)
- **LLM Integration:** `generate_broadcast_news` takes the raw outputs from the scrapers and asks an Anthropic LLM (Claude-3-Opus) to perform the role of `broadcast_news_writer`. It enforces broadcast rules (no markdown, natural transitions, 60-120 seconds per topic). (Ollama integration is also supported in the codebase).
- **Audio Engine:** `text_to_audio_elevenlabs_sdk` sends the finished script to ElevenLabs utilizing the `eleven_multilingual_v2` model for highly realistic, human-like voice synthesis. `tts_to_audio` using gTTS acts as an alternative/fallback.

---

## ✨ Features
- 🗞️ **Premium Web Scraping:** Bypasses paywalls and bot detection natively using BrightData Web Unlockers.
- 🕵️‍♂️ **Agentic Reddit Scraping:** Extracts live Reddit sentiment via advanced MCP (Model Context Protocol) Agents—reading JS-heavy threads with ease.
- 🎙️ **AI-Powered Synthesis:** Claude-3-Opus rewrites messy headlines into a seamless TV/Radio broadcast format.
- 🔊 **Studio Quality Audio:** Text-to-speech provided by ElevenLabs.
- ⚡ **Asynchronous & Resilient:** Backed by auto-retries, exponential backoffs, and rate-limiting to prevent server overloads.

---

## 🛠 Prerequisites
- Python 3.9+
- **Anthropic API Key:** For text summarization and script generation.
- **BrightData Account:** For Web Unlocker and MCP credentials (https://brightdata.com).
- **ElevenLabs Account:** For high-quality voice synthesis (https://elevenlabs.io).

---

## 🚀 Quick Start

1. **Clone the Dojo**
```bash
git clone https://github.com/AIwithhassan/newsninja.git
cd newsninja-main
```

2. **Install Dependencies**
Using Pipenv (Recommended):
```bash
pipenv install
pipenv shell
```
*Or use `pip install -r requirements.txt` if available.*

3. **Ninja Secrets (Environment Setup)**
Create a `.env` file in the root directory:
```bash
cp .env.example .env
```
Populate it with your keys:
```env
# AI Models
ANTHROPIC_API_KEY="your_anthropic_key"
OLLAMA_HOST="http://localhost:11434" # Optional local fallback

# Bright Data (Scraping)
BRIGHTDATA_API_KEY="your_brightdata_key"
BRIGHTDATA_WEB_UNLOCKER_ZONE="your_web_unlocker_zone"
API_TOKEN="your_brightdata_mcp_api_token"
WEB_UNLOCKER_ZONE="your_brightdata_mcp_zone"

# ElevenLabs (Audio)
ELEVEN_API_KEY="your_elevenlabs_key"
```

4. **Run the Backend**
In your first terminal, start the FastAPI server:
```bash
python backend.py
```

5. **Run the Frontend**
In a second terminal, launch Streamlit:
```bash
streamlit run frontend.py
```
*The app will be available at `http://localhost:8501`. Customize your topics and blast off!*

---

## 📁 Project Structure

```text
.
├── frontend.py          # Streamlit user interface
├── backend.py           # FastAPI orchestrator & endpoints
├── news_scraper.py      # Google News search and BrightData scraping logic
├── reddit_scraper.py    # MCP-based Agent for Reddit crawling and sentiment analysis
├── utils.py             # Core utilities (HTML cleaning, LLM prompting, TTS generation)
├── models.py            # Pydantic data models for typed requests/responses
├── Pipfile & .lock      # Python dependency definitions
├── .env                 # Environment variables (Ignored in Git)
└── audio/               # Directory where generated MP3 files are stored temporarily
```

---

## 💡 Technical Choices & "The Why"

- **Why BrightData?** Modern sites heavily utilize Cloudflare and CAPTCHAs. Traditional request-based scraping (`requests.get`) fails 90% of the time on Reddit and news sites. BrightData routes traffic through proxies and solves CAPTCHAs implicitly.
- **Why LangGraph / MCP for Reddit?** Reddit requires traversing threads and reading context. Giving an LLM Agent the "Tool" of BrightData via MCP allows the AI to literally browse and reason about the page structure independently, yielding far better sentiment extraction than raw Regex/BS4 scraping.
- **Why ElevenLabs?** While `gTTS` is free, it sounds robotic. ElevenLabs interprets the punctuation and structure generated by Claude to add natural pauses, breaths, and intonation, which is vital for the "Broadcast" experience the project goes for.

---

*"In the darkness of information overload, be the ninja."* 🌑