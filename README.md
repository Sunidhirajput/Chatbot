#  Power BI Guidelines Chatbot

A RAG-powered chatbot that answers questions **only** from your uploaded PDF document. Built with Streamlit, LangChain, ChromaDB, and Groq.

## Features

- PDF-scoped Q&A — answers strictly from document content
- Conversation memory for follow-up questions
- PDF upload via sidebar
- Source citations with page numbers
- Responsive Streamlit UI

## Prerequisites

- Python 3.10 or higher
- [Groq API key](https://console.groq.com) (free tier available)

## Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd chatbot-bi
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Edit `.env` and add your Groq API key:

```
GROQ_API_KEY=your_actual_api_key_here
```

### 5. Build the knowledge base

Place your PDF at `data/Power BI User Guidelines.pdf` (included in repo), then run:

```bash
python src/ingestion.py
```

This creates the `vector_store/` folder locally (not committed to git).

### 6. Run the app

```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

## Project Structure

```
chatbot-bi/
├── app.py                  # Streamlit UI entry point
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── data/
│   └── Power BI User Guidelines.pdf
└── src/
    ├── document_manager.py # PDF upload & indexing
    ├── ingestion.py        # Offline PDF → vector DB
    ├── llm_chain.py        # RAG engine
    └── memory.py           # Conversation memory
```

## Usage

1. Ask questions in the chat input at the bottom.
2. Upload a different PDF from the **sidebar** if needed.
3. Use **Clear Chat History** to reset conversation memory.

## Git Notes

| File / Folder     | Committed? | Notes                          |
|-------------------|------------|--------------------------------|
| `.env`            | No         | Contains your API key          |
| `vector_store/`   | No         | Generated locally by ingestion |
| `venv/`           | No         | Local virtual environment      |
| `.env.example`    | Yes        | Template for other developers  |

## License

Internal use — corporate Power BI guidelines assistant.
