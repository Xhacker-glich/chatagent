import sqlite3

from langgraph.graph import StateGraph , START, END
from typing import TypedDict, Annotated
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
from datetime import datetime
import arxiv
import wikipedia
import requests
import time
from pypdf import PdfReader 






load_dotenv()

from langgraph.graph import add_messages




BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge_files"
KNOWLEDGE_DIR.mkdir(exist_ok=True)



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












tools = [search_tool, calculator,yt_search_tool,wikipedia_search,current_date_time]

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




