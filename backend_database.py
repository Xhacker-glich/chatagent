import sqlite3

from langgraph.graph import StateGraph , START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import load_dotenv

import _sqlite3



load_dotenv()

from langgraph.graph import add_messages


class ChatState(TypedDict):

    messages:Annotated[list[BaseMessage],add_messages]





llm = ChatGroq(model = 'openai/gpt-oss-120b')
def chat_node(state:ChatState):
    #take user query from state
    messages = state['messages']

    response = llm.invoke(messages)

    return {'messages':[response]}


conn = sqlite3.connect(database='chatbot.db',check_same_thread=False)
checkpointer = SqliteSaver(conn = conn)
graph = StateGraph(ChatState)


graph.add_node('chat_node',chat_node)

graph.add_edge(START,"chat_node")

graph.add_edge('chat_node',END)


chatbot = graph.compile(checkpointer=checkpointer)

def retrive_all_threads():
    all_threads = set()

    for checkpoint in checkpointer.list(None):
        thread_id = checkpoint.config["configurable"]["thread_id"]
        all_threads.add(thread_id)

    return list(all_threads)




