# Agentic NewsRadar 🗞️

An agentic AI-powered news chatbot built with LangGraph, Claude, and Serper API. 
Agentic NewsRadar automatically classifies your query, fetches real-time news, and delivers 
a clean summarized brief — with memory of your conversation.

## Live Demo
🚀 [Try AgenticNewsRadar](https://agenticnewsradar-ai.streamlit.app)

## Demo
![Agentic NewsRadar Demo](demo.png)
<img width="2545" height="995" alt="image" src="https://github.com/user-attachments/assets/35ba56c6-2e1f-42ae-9fd7-19023c59269f" />


## Features
- 🤖 **Agentic routing** — LangGraph classifies queries into Technology, Finance, or Sports
- 📡 **Real-time news** — Serper API fetches live articles, not AI-generated content
- 🧠 **Conversation memory** — Claude remembers context across follow-up questions
- 🔄 **Validator loop** — automatically retries if results are insufficient
- 💬 **Chat interface** — built with Streamlit for a clean conversational experience
- 📊 **Agent dashboard** — live view of query routing and session stats

## Architecture
```
User Query
    ↓
RouteLogic (Claude) → classifies: Technology / Finance / Sports
    ↓
Query Cleaner → extracts clean search terms
    ↓
Fetcher Node → Serper API retrieves live news articles
    ↓
Validator Node → checks result quality, retries if needed (max 2x)
    ↓
Summarizer (Claude) → writes news brief from real articles
    ↓
Streamlit UI → displays to user with conversation history
```

## Tech Stack
- **LangGraph** — agentic workflow orchestration
- **Anthropic Claude** — LLM for routing, summarization, and conversation
- **Serper API** — real-time Google News search
- **Streamlit** — frontend chat interface
- **Python 3.11**

## Getting Started

### Prerequisites
- Python 3.11
- Anthropic API key — [get one here](https://console.anthropic.com/)
- Serper API key — [get one here](https://serper.dev/)

### Installation

1. Clone the repository
```bash
git clone https://github.com/tshetennsherpa-sudo/NewsGenie_Langgraph.git
cd NewsGenie_Langgraph
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Set up environment variables
```bash
cp .env.example .env
```
Then edit `.env` and add your API keys:
```
ANTHROPIC_API_KEY=your_anthropic_api_key_here
SERPER_API_KEY=your_serper_api_key_here
```

4. Run the app
```bash
py -3.11 -m streamlit run app.py
```

5. Open your browser at `http://localhost:8501`

## Project Structure
```
NewsGenie_Langgraph/
│
├── app.py              # Main application — LangGraph workflow + Streamlit UI
├── search_news.py      # Serper API integration
├── .env                # API keys (never commit this)
├── .env.example        # Template for environment variables
├── .gitignore          # Excludes .env and cache files
└── requirements.txt    # Python dependencies
```

## How It Works

### Query Differentiation
Every user query passes through `RouteLogic` — a Claude-powered classifier that 
categorizes the input into Technology, Finance, or Sports. Ambiguous or follow-up 
queries default to the previous category for context continuity.

### Real-Time News Integration
Instead of relying on Claude's training data, Agentic NewsRadar uses Serper API to fetch 
live Google News articles. A query cleaner extracts concise search terms before 
hitting the API, improving result quality.

### Validator Loop (Agentic Behavior)
After fetching news, a validator node checks if results meet quality thresholds. 
If the output is too short or empty, the system automatically retries with a refined 
query — up to 2 times before forcing a pass.

### Conversation Memory
The last 4 messages are passed as context to Claude on every request, enabling 
natural follow-up questions like "How about their stock price?" after asking about Tesla.

## Example Queries
- "Latest AI news today"
- "How is Bitcoin performing?"
- "Premier League results this week"
- "What is happening with Apple stock?"
- "Tell me about recent cybersecurity attacks"

## Limitations
- Sports scores may not be real-time — Serper fetches news articles, not live score feeds
- News freshness depends on Serper API results (typically within 24-48 hours)
- Serper free tier: 2,500 searches/month

## Future Enhancements
- [ ] Deploy to Streamlit Cloud
- [ ] Add dedicated sports scores API (API-Football)
- [ ] Multi-topic parallel queries ("AI stocks and NBA")
- [ ] Ambiguous query clarification dialog
- [ ] PDF export of news briefs

## Author
**Tsheten Sherpa**  
[GitHub](https://github.com/tshetennsherpa-sudo)

## License
MIT License
```

A few things to do after pasting:

1. **Take a screenshot** of your app and save it as `demo.png` in the project root — that fills in the demo image
2. **Create `.env.example`** if you haven't yet:
```
ANTHROPIC_API_KEY=your_anthropic_api_key_here
SERPER_API_KEY=your_serper_api_key_here
