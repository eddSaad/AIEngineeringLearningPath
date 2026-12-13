from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from typing import List, Union, TypedDict
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

class AgentState(TypedDict):
    message: List[Union[HumanMessage, AIMessage]]

def process_message(state: AgentState) -> AgentState:
    """A node that processes the message using the LLM"""
    response = llm.invoke(state["message"])
    state["message"].append(AIMessage(content=response.content))
    print("AI:", response.text)
    return state

graph = StateGraph(AgentState)
graph.add_node("process_message", process_message)
graph.add_edge(START, "process_message")
graph.add_edge("process_message", END)
agent = graph.compile()

conversational_memory = []

user_input = input("Enter your message: ")
while user_input.lower() != "exit":
    conversational_memory.append(HumanMessage(content=user_input))
    result = agent.invoke({"message": conversational_memory})
    user_input = input("Enter your message: ")