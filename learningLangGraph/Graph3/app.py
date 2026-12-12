from langgraph.graph import StateGraph
from typing import List, TypedDict
from IPython.display import Image, display

class AgentState(TypedDict):
    skills: List[str]
    name: str
    age : int
    result: str

def firstNode(state: AgentState) -> AgentState:
    """A node that greet the user"""
    state["result"] = f"Hi {state['name']}"
    return state

def secondNode(state: AgentState) -> AgentState:
    """A node that describe user age"""
    state["result"] = state["result"] + f" and you are {state['age']} years old"
    return state

def thirdNode(state: AgentState) -> AgentState:
    """A node that describe user skills"""
    state["result"] = state["result"] + f" and your skills are {', '.join(state['skills'])}"
    return state


graph = StateGraph(AgentState)
graph.add_node("first", firstNode)
graph.add_node("second", secondNode)
graph.add_node("third", thirdNode)
graph.add_edge("first", "second")
graph.add_edge("second", "third")
graph.set_entry_point("first")
graph.set_finish_point("third")
app = graph.compile()


display(Image(app.get_graph().draw_mermaid_png))

result = app.invoke({"skills": ["Python", "JavaScript"], "name": "Charlie", "age": 30})
print(result["result"])


