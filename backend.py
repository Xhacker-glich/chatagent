from langgraph.graph import StateGraph , START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv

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



checkpointer = MemorySaver()
graph = StateGraph(ChatState)


graph.add_node('chat_node',chat_node)

graph.add_edge(START,"chat_node")

graph.add_edge('chat_node',END)


chatbot = graph.compile(checkpointer=checkpointer)




