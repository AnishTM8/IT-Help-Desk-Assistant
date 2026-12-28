# 💬 IT Helpdesk Assistant (RAG)

An AI-powered IT support assistant that searches 1,000 past helpdesk tickets using vector similarity, blocks off-topic queries with a distance guardrail, and generates plain-English troubleshooting steps with inline ticket citations.

**Live Demo:** [itdesk.streamlit.app](https://itdesk.streamlit.app)

## Features
- **Semantic Ticket Search:** Uses **ChromaDB** to retrieve the most relevant historical tickets even with short queries or typos.
- **Off-Topic Guardrail:** Filters out unrelated queries (distance threshold `1.45`) before calling the LLM to save tokens and prevent hallucinations.
- **Dual-Model Fallback:** Calls `gemini-3.5-flash-lite` with automatic fallback to `gemini-helium` if the primary model is unavailable.
- **User-Friendly UI:** Clean, responsive **Streamlit** interface featuring quick-start example buttons, plain-English confidence badges, expandable source tickets, and collapsible developer settings.

## Tech Stack
- **Frontend:** Streamlit
- **Vector Database:** ChromaDB
- **LLM:** Google Gemini API (`google-genai`)
- **Language:** Python

## Run Locally
1. Clone the repository:
   git clone [https://github.com/AnishTM8/IT-Help-Desk-Assistant.git](https://github.com/AnishTM8/IT-Help-Desk-Assistant.git)
   cd IT-Help-Desk-Assistant
   
2. Install dependencies:
pip install -r requirements.txt

3. Set your Gemini API key:
Windows (CMD): set GEMINI_API_KEY=your_api_key_here
macOS/Linux: export GEMINI_API_KEY=your_api_key_here

4. Launch the app:
streamlit run app.py
