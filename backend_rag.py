import sqlite3

from langgraph.graph import StateGraph , START, END
from typing import Annotated, Any, Dict, Optional, TypedDict
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun, YouTubeSearchTool
from langchain_community.tools.azure_cognitive_services.utils import download_audio_from_url
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_community.tools import DuckDuckGoSearchRun
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime
from langchain_community.vectorstores import FAISS
from langgraph.graph import add_messages
import tempfile
import wikipedia
import requests
from langchain_huggingface import HuggingFaceEmbeddings
import time
import os
from langchain_community.document_loaders import PyPDFLoader






load_dotenv()






BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge_files"
KNOWLEDGE_DIR.mkdir(exist_ok=True)



embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

llm = ChatGroq(model = 'openai/gpt-oss-120b')

search_tool = DuckDuckGoSearchRun(
    region="us-en",
    backend="duckduckgo"
)

yt_search_tool = YouTubeSearchTool()


@tool
def calculator(first_num: float, second_num: float, operation: str) -> dict:
    """
    Perform a basic arithmetic operation on two numbers.
    Supported operations: add, sub, mul, div
    """
    try:
        if operation == "add":
            result = first_num + second_num
        elif operation == "sub":
            result = first_num - second_num
        elif operation == "mul":
            result = first_num * second_num
        elif operation == "div":
            if second_num == 0:
                return {"error": "Division by zero is not allowed"}
            result = first_num / second_num
        else:
            return {"error": f"Unsupported operation '{operation}'"}
        
        return {"first_num": first_num, "second_num": second_num, "operation": operation, "result": result}
    except Exception as e:
        return {"error": str(e)}

@tool
def rag_tool(query: str, thread_id: Optional[str] = None) -> dict:
    """
    Retrieve relevant information from the uploaded PDF for this chat thread.
    Always include the thread_id when calling this tool.
    """
    retriever = _get_retriever(thread_id)
    if retriever is None:
        return {
            "error": "No document indexed for this chat. Upload a PDF first.",
            "query": query,
        }

    result = retriever.invoke(query)
    context = [doc.page_content for doc in result]
    metadata = [doc.metadata for doc in result]

    return {
        "query": query,
        "context": context,
        "metadata": metadata,
        "source_file": _THREAD_METADATA.get(str(thread_id), {}).get("filename"),
    }

@tool
def current_date_time(query: str) -> str:
    """Get the current local date, time and timezone of this computer."""
    now = datetime.now().astimezone()
    return now.strftime("%A, %d %B %Y, %I:%M:%S %p %Z")







@tool
def wikipedia_search(query: str) -> str:
    """Search Wikipedia and return a short summary with the source URL."""

    if not query or not query.strip():
        return "Please provide a topic to search."

    url = "https://en.wikipedia.org/w/api.php"

    headers = {
        "User-Agent": "SarojAIChatbot/1.0 (Python educational project)"
    }

    try:
        # Search for relevant Wikipedia pages
        search_response = requests.get(
            url,
            params={
                "action": "query",
                "list": "search",
                "srsearch": query.strip(),
                "srlimit": 3,
                "format": "json"
            },
            headers=headers,
            timeout=15
        )

        search_response.raise_for_status()
        search_data = search_response.json()

        results = search_data.get("query", {}).get("search", [])

        if not results:
            return f"No Wikipedia results found for '{query}'."

        # Try the available results until a summary is retrieved
        for item in results:
            page_title = item["title"]

            summary_response = requests.get(
                url,
                params={
                    "action": "query",
                    "prop": "extracts",
                    "exintro": True,
                    "explaintext": True,
                    "exsentences": 5,
                    "redirects": 1,
                    "titles": page_title,
                    "format": "json"
                },
                headers=headers,
                timeout=15
            )

            summary_response.raise_for_status()
            summary_data = summary_response.json()

            pages = summary_data.get("query", {}).get("pages", {})

            for page in pages.values():
                summary = page.get("extract", "")

                if summary.strip():
                    title = page.get("title", page_title)
                    page_url = (
                        "https://en.wikipedia.org/wiki/"
                        + requests.utils.quote(title.replace(" ", "_"), safe="()")
                    )

                    return (
                        f"Title: {title}\n"
                        f"Summary: {summary}\n"
                        f"URL: {page_url}"
                    )

        return "Wikipedia pages were found, but no summary was available."

    except requests.exceptions.Timeout:
        return "Wikipedia request timed out. Please try again."

    except requests.exceptions.HTTPError as exc:
        return f"Wikipedia HTTP error: {exc}"

    except requests.exceptions.RequestException as exc:
        return f"Wikipedia network error: {exc}"

    except ValueError as exc:
        return f"Wikipedia returned invalid JSON: {exc}"

    except Exception as exc:
        return f"Wikipedia search failed: {type(exc).__name__}: {exc}"


_THREAD_RETRIEVERS: Dict[str, Any] = {}
_THREAD_METADATA: Dict[str, dict] = {}

def _get_retriever(thread_id: Optional[str]):
    """Fetch the retriever for a thread if available."""
    if thread_id and thread_id in _THREAD_RETRIEVERS:
        return _THREAD_RETRIEVERS[thread_id]
    return None


def ingest_pdf(file_bytes: bytes, thread_id: str, filename: Optional[str] = None) -> dict:
    """
    Build a FAISS retriever for the uploaded PDF and store it for the thread.

    Returns a summary dict that can be surfaced in the UI.
    """
    if not file_bytes:
        raise ValueError("No bytes received for ingestion.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(file_bytes)
        temp_path = temp_file.name

    try:
        loader = PyPDFLoader(temp_path)
        docs = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200, separators=["\n\n", "\n", " ", ""]
        )
        chunks = splitter.split_documents(docs)

        vector_store = FAISS.from_documents(chunks, embeddings)
        retriever = vector_store.as_retriever(
            search_type="similarity", search_kwargs={"k": 4}
        )

        _THREAD_RETRIEVERS[str(thread_id)] = retriever
        _THREAD_METADATA[str(thread_id)] = {
            "filename": filename or os.path.basename(temp_path),
            "documents": len(docs),
            "chunks": len(chunks),
        }

        return {
            "filename": filename or os.path.basename(temp_path),
            "documents": len(docs),
            "chunks": len(chunks),
        }
    finally:
        # The FAISS store keeps copies of the text, so the temp file is safe to remove.
        try:
            os.remove(temp_path)
        except OSError:
            pass










tools = [search_tool, calculator,yt_search_tool,wikipedia_search,current_date_time,rag_tool]

llm_with_tools = llm.bind_tools(tools)

#************State*********
class ChatState(TypedDict):
    messages:Annotated[list[BaseMessage],add_messages]

#***********chat Node*************
def chat_node(state:ChatState):
    #take user query from state
    messages = state['messages']

    response = llm_with_tools.invoke(messages)

    return {'messages':[response]}

tool_node = ToolNode(tools)


conn = sqlite3.connect(database='chatbot.db',check_same_thread=False)
checkpointer = SqliteSaver(conn = conn)
graph = StateGraph(ChatState)


graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, "chat_node")

graph.add_conditional_edges("chat_node",tools_condition)
graph.add_edge('tools', 'chat_node')
graph.add_edge('chat_node',END)


chatbot = graph.compile(checkpointer=checkpointer)

def retrive_all_threads():
    all_threads = set()

    for checkpoint in checkpointer.list(None):
        thread_id = checkpoint.config["configurable"]["thread_id"]
        all_threads.add(thread_id)

    return list(all_threads)

def thread_has_document(thread_id: str) -> bool:
    return str(thread_id) in _THREAD_RETRIEVERS

def thread_document_metadata(thread_id: str) -> dict:
    return _THREAD_METADATA.get(str(thread_id), {})


