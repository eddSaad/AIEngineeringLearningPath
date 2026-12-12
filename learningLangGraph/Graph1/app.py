from langgraph.graph import StateGraph
from typing import Dict, TypedDict
from IPython.display import Image, display

class AgentState(TypedDict):

    message : str

def compliment_node(state: AgentState) -> AgentState:
    """A node that give compliment to user"""
    state["message"] = state["message"] + ", you're doing an amazing job learning langGraph"
    return state


graph = StateGraph(AgentState)
graph.add_node("compliment", compliment_node)
graph.set_entry_point("compliment")
graph.set_finish_point("compliment")
app = graph.compile()


display(Image(app.get_graph().draw_mermaid_png))

result = app.invoke({"message": "Bob"})
print(result["message"])


