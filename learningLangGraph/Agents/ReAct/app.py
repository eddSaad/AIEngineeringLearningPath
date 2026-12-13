from typing import Sequence, TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool

load_dotenv()  # Load environment variables from .env file

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

@tool
def add(a: int, b: int) -> int:
    """A tool that adds two numbers"""
    return a + b

@tool
def multiply(a: int, b: int) -> int:
    """A tool that multiplies two numbers"""
    return a * b
tools = [add, multiply]

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite").bind_tools(tools)

def process_message(state: AgentState) -> AgentState:
    """A node that processes the message using the LLM"""
    response = llm.invoke([SystemMessage(content="You are a helpful assistant.")] + state["messages"])
    return {"messages": [response]}
   

def should_coontinue(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    if not last_message.tool_calls:
        return "end"
    else:
        return "continue"
    

graph = StateGraph(AgentState)
graph.add_node("process_message", process_message)

tool_node = ToolNode(tools=tools)
graph.add_node("tool", tool_node)

graph.add_edge(START, "process_message")
graph.add_edge("tool", "process_message")

graph.add_conditional_edges(
    "process_message",
    should_coontinue,
    {
        "continue": "tool",
        "end": END
    }
)


agent = graph.compile()

def print_stream(stream):
    for s in stream:
        message = s["messages"][-1]
        if isinstance(message, tuple):
            print(message)
        else:
            message.pretty_print()

inputs = {"messages": [("user", "Add 40 + 12 and then multiply the result by 6. Also tell me a joke please.")]}
print_stream(agent.stream(inputs, stream_mode="values"))