from typing import List, TypedDict
from IPython.display import Image, display
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

class AgentState(TypedDict):
    message: List[HumanMessage]


llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

def process_message(state: AgentState) -> AgentState:
    """A node that processes the message using the LLM"""
    response = llm.invoke(state["message"])
    print("LLM Response:", response.text)  # Print the LLM response
    return state


graph = StateGraph(AgentState)
graph.add_node("process_message", process_message)
graph.add_edge(START, "process_message")
graph.add_edge("process_message", END)
agent = graph.compile()

user_input = input("Enter your message: ")
while user_input.lower() != "exit":
    result = agent.invoke({"message": [HumanMessage(content=user_input)]})
    user_input = input("Enter your message (or type 'exit' to quit): ")