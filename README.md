# 🤖 ChatAgent – AI-Powered Multi-Utility Chatbot

An intelligent conversational AI assistant built using **Python, LangChain, LangGraph, and Groq LLMs**. ChatAgent combines conversational AI, tool calling, Retrieval-Augmented Generation (RAG), and persistent chat history to provide a versatile assistant.

It can answer general questions, search the web, retrieve information from uploaded PDF documents, perform calculations, search YouTube and Wikipedia, and provide date and time information.

## ✨ Key Features

- **AI-Powered Conversations:** Natural language conversations powered by Groq LLM.
- **RAG-Based PDF Question Answering:** Upload PDF documents and ask questions based on their content.
- **Web Search:** Retrieve information using DuckDuckGo search.
- **YouTube Search:** Search for relevant YouTube videos.
- **Wikipedia Integration:** Retrieve topic summaries and information.
- **Calculator Tool:** Perform addition, subtraction, multiplication, and division.
- **Date & Time Tool:** Get current local date and time.
- **Persistent Chat History:** Save conversations using SQLite.
- **Multiple Conversations:** Create new chats and revisit previous conversations.
- **Streaming Responses:** Display AI responses as they are generated.
- **MCP Integration:** Explore external tool integrations through the Model Context Protocol.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| LLM | Groq – GPT-OSS 120B |
| AI Framework | LangChain |
| Agent Orchestration | LangGraph |
| User Interface | Streamlit |
| Vector Database | FAISS |
| Embedding Model | all-MiniLM-L6-v2 |
| Database | SQLite |
| PDF Processing | PyPDFLoader |
| Web Search | DuckDuckGo |
| External Knowledge | Wikipedia, YouTube |
| Tool Integration | MCP |
| Environment Management | Python dotenv |

## 🏗️ Project Architecture

```text
                 User
                   |
                   v
            Streamlit Frontend
                   |
                   v
             LangGraph Agent
                   |
                   v
              Groq LLM
                   |
            Tool Selection
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
   Web Search   Calculator   Wikipedia
       |
       +----------+
       |          |
       v          v
   YouTube       PDF RAG
   Search       Retrieval
                  |
                  v
             FAISS Vector Store
                  |
                  v
              PDF Context
                  |
                  v
             Groq LLM Response
                  |
                  v
             User Interface

       SQLite: Conversation Persistence
```

## 📂 Project Structure

```text
ChatAgent/
│
├── backend.py
├── backend_database.py
├── backend_mcp.py
├── backend_rag.py
├── backend_tool.py
│
├── frontend2.py
├── frontend3.py
├── frontend4.py
├── frontend5.py
├── frontend_chatbot.py
├── frontend_rag.py
│
├── mcp_cal.py
│
├── basic_cahtbot.ipynb
├── persistance.ipynb
│
├── req.txt
├── .env
├── .gitignore
│
└── chatbot.db
```

### Main Components

- `backend_rag.py` – LangGraph agent, PDF ingestion, FAISS retrieval, and tool execution.
- `frontend_rag.py` – Main Streamlit interface with PDF upload and chat functionality.
- `backend_mcp.py` – Backend implementation with external tool integrations.
- `backend_tool.py` – Tool-calling chatbot backend.
- `backend_database.py` – Database-related chatbot implementation.
- `mcp_cal.py` – MCP calculator tool implementation.

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/silintsarojkumar/ChatAgent.git

cd ChatAgent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r req.txt
```

Install Streamlit if it is not already installed:

```bash
pip install streamlit
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from [Groq Console](https://console.groq.com/).

### 5. Run the Application

Run the main RAG chatbot:

```bash
python -m streamlit run frontend_rag.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## 💬 Example Use Cases

**1. General AI Conversation**

Ask questions and receive AI-generated responses.

**2. PDF-Based Question Answering**

- Upload a PDF document.
- Ask questions about its content.
- Retrieve relevant information using FAISS.
- Generate contextual responses using the LLM.

**3. Web Research**

Ask questions that require external information through DuckDuckGo, YouTube, or Wikipedia tools.

**4. Mathematical Operations**

Ask the assistant to calculate mathematical expressions using its calculator tool.

**5. Conversation Management**

Create multiple conversations and revisit previously saved chat histories.

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | API key required to access Groq LLM |

Never commit your API keys or other sensitive credentials to GitHub.

## 🚀 Future Improvements

- Add voice-based interaction.
- Improve RAG retrieval accuracy and response evaluation.
- Add source citations for retrieved PDF content.
- Introduce additional MCP server integrations.
- Add support for more document formats.
- Improve error handling and deployment readiness.

## 👨‍💻 Author

**Saroj Kumar**

B.Tech – Computer Science & Engineering (AI & ML)

- GitHub: [@silintsarojkumar](https://github.com/silintsarojkumar)
- LinkedIn: [Saroj Kumar](https://www.linkedin.com/in/sarojkumariitm/)
- Portfolio: [sarojkumar.vercel.app](https://sarojkumar.vercel.app/)

---

⭐ If you find this project interesting, consider giving it a star!

**Built with Python, LangChain, LangGraph, and Generative AI.**
