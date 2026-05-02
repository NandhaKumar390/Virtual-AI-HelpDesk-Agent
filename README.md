# AI Documentation Assistant (RAG Conversational Agent)

A sophisticated Conversational AI Assistant built using Python, Streamlit, and Hugging Face. This project implements a Retrieval-Augmented Generation (RAG) architecture to dynamically crawl documentation websites, index their contents using vector embeddings, and answer user queries in a highly contextual, conversational manner.

This project was built as part of the technical selection process for the **Virtual AI Assistant** task.

## 🚀 Key Features

*   **Dynamic Web Crawling**: Automatically scrapes and processes documentation from a user-provided base URL.
*   **Retrieval-Augmented Generation (RAG)**: Uses FAISS and `sentence-transformers` to create semantic vector embeddings of crawled text, ensuring answers are strictly based on actual documentation rather than hallucinated facts.
*   **Advanced Conversational Memory**: Remembers the context of previous questions in the chat session.
*   **Smart Query Reformulation**: Before searching the vector database, the AI intelligently rewrites vague follow-up questions (e.g., "How do I do that?") into standalone, context-rich queries.
*   **Streaming Responses**: Delivers an optimized user experience by streaming the AI's response word-by-word instantly.
*   **Modern Web UI**: A clean, intuitive interface built with Streamlit's native chat elements.

## 🛠️ Technology Stack

*   **Frontend**: Streamlit
*   **LLM Inference**: Hugging Face Inference API (`meta-llama/Meta-Llama-3-8B-Instruct`)
*   **Vector Database / Search**: FAISS (Facebook AI Similarity Search)
*   **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2`
*   **Web Scraping**: BeautifulSoup4
*   **Language**: Python 3.12

## ⚙️ Installation & Setup

1. **Clone the repository** (or download the source code).
2. **Navigate to the project directory**:
   ```bash
   cd askDocu
   ```
3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Environment Variables**:
   Create a `.env` file in the root directory and add your Hugging Face API Token:
   ```env
   HF_API_TOKEN=your_huggingface_token_here
   ```

## 🎮 How to Run

### Option 1: Web Interface (Recommended)
To launch the conversational AI web interface, run:
```bash
python -m streamlit run chatbot_app.py
```
1. Open the provided `localhost` link in your browser.
2. Enter a documentation URL in the sidebar (e.g., `https://docs.python.org/3/`) and click "Start Crawling".
3. Once indexed, start chatting with the agent!

### Option 2: Command Line Interface
If you prefer testing the RAG engine in a terminal:
```bash
python qa_agent.py --url https://example.com/help
```

## 🧠 Architecture Flow

1. **Ingestion**: `modules/crawler.py` extracts text from the target URL.
2. **Vectorization**: `modules/vector_store.py` chunks the text, generates embeddings using `MiniLM`, and stores them in FAISS.
3. **Conversational Chat**: `chatbot_app.py` captures user input and maintains session history.
4. **Reformulation & Retrieval**: `modules/qa_engine.py` passes the chat history to Llama-3 to rewrite the query, then queries FAISS for the most relevant chunks.
5. **Generation**: The retrieved context and the rewritten query are sent to Llama-3, which streams a highly accurate, contextual response back to the user interface.
