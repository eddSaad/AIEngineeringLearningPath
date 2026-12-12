import random

from langgraph.graph import StateGraph, START, END
from typing import List, TypedDict
from IPython.display import Image, display

class AgentState(TypedDict):
    name: str
    guess: List[int]
    attempts: int
    lower_bound: int
    upper_bound: int

def setup_game(state: AgentState) -> AgentState:
    """A node that sets up the game by initializing the lower and upper bounds"""
    state["lower_bound"] = 1
    state["upper_bound"] = 20
    state["attempts"] = 0
    return state

def make_guess(state: AgentState) -> AgentState:
    """A node that makes a guess"""
    guess = random.randint(state["lower_bound"], state["upper_bound"])
    state["guess"].append(guess)
    return state


def check_guess(state: AgentState) -> AgentState:
    """A node that checks the guess and updates the bounds accordingly"""
    last_guess = state["guess"][-1]
    state["attempts"] += 1
    if last_guess < 7:
        state["lower_bound"] = last_guess + 1
    elif last_guess > 7:
        state["upper_bound"] = last_guess - 1
    return state

def is_game_over(state: AgentState) -> AgentState:
    """A node that checks if the game is over"""
    if state["guess"][-1] == 7:
        return END
    else:
        return "loop"


graph = StateGraph(AgentState)
graph.add_node("setup", setup_game)
graph.add_node("guess", make_guess)
graph.add_node("hint_node", check_guess)
graph.add_node("is_game_over", is_game_over)

graph.add_conditional_edges(
    "hint_node",
    is_game_over,
    {
        "loop": "guess",
        END: END
    }
)

graph.add_edge(START, "setup")
graph.add_edge("setup", "guess")
graph.add_edge("guess", "hint_node")





app = graph.compile()


display(Image(app.get_graph().draw_mermaid_png))

result = app.invoke({
    "name": "Player1",
    "guess": [],
    "attempts": 0,
    "lower_bound": 0,
    "upper_bound": 0
})

print(f"Game over! The correct number was 7. Total attempts: {result['attempts']}. Guesses: {result['guess']}")


