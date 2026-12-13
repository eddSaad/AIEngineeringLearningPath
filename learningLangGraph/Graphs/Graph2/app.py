from langgraph.graph import StateGraph
from typing import List, TypedDict
from IPython.display import Image, display

class AgentState(TypedDict):
    values: List[int]
    name: str
    operation : str
    result: int
    message: str

def execute_operation(state: AgentState) -> AgentState:
    """A node that executes an operation on a list of values"""
    if state["operation"] == "+":
        state["result"] = sum(state["values"])
        state["message"] = f"Hi {state['name']}, the sum is {state['result']}"
    elif state["operation"] == "*":
        result = 1
        for value in state["values"]:
            result *= value
        state["result"] = result
        state["message"] = f"Hi {state['name']}, the product is {state['result']}"
    else:
        state["message"] = f"Hi {state['name']}, the operation '{state['operation']}' is not supported."

    return state
graph = StateGraph(AgentState)
graph.add_node("operation", execute_operation)
graph.set_entry_point("operation")
graph.set_finish_point("operation")
app = graph.compile()


display(Image(app.get_graph().draw_mermaid_png))

result = app.invoke({"values": [1, 2, 3, 4], "name": "Alice", "operation": "*"})
print(result["message"])


