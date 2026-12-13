from typing import Sequence, TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool

load_dotenv()  # Load environment variables from .env file

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

document_content = ""



@tool
def update(content: str) -> str:
    """a tool that make possible to update the content of a document"""
    global document_content
    document_content = content
    return f"Document has been updated successfully! The current content is:\n{document_content}"



@tool
def save(file_path: str) -> str:
    """a tool that save content in a file text"""

    global document_content
    if not file_path.endswith(".txt"):
        file_path += ".txt"

    
    try:
        with open(file_path, 'w') as file:
            file.write(document_content)
        print(f"\n💾 Document has been saved to: {file_path}")
        return f"Document has been saved successfully to '{file_path}'."
    
    except Exception as e:
        return f"Error saving document: {str(e)}"


tools =[update, save]
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite").bind_tools(tools)


def process_message(state: AgentState) -> AgentState:
    """ A NODE THAT PROCESS USER INPUT"""
    global document_content
    
    if not state["messages"]:
        print("\nI'm ready to help you update a document. What would you like to create?")

    user_input = input("\nWhat would you like to do with the document? ")
    print(f"\n👤 USER: {user_input}")
    user_message = HumanMessage(content=user_input)


        
    system_message = SystemMessage(content="" \
    "You are a helpful assistant that can update and save a document. " \
    "You have access to two tools: " \
    "   'update' which allows you to update the content of the document, "
    "   and 'save' which allows you to save the document to a specified file path." \
    "   Please use these tools as needed based on user input." \
    "here is the current content of the document: " + document_content)

    response = llm.invoke([system_message] + list(state["messages"]) + [user_message])
    if hasattr(response, "tool_calls") and response.tool_calls:
        print(f"🔧 USING TOOLS: {[tc['name'] for tc in response.tool_calls]}")
    return {"messages": [user_message, response]}


def should_continue(state: AgentState): 
    """an edge that decide weither to use tool or finish"""
    messages = state["messages"]

    if not messages:
        return "continue"
    last_message = messages[-1]
    if(isinstance(last_message, ToolMessage) and 
        "saved" in last_message.content.lower() and
        "document" in last_message.content.lower()):
        return "end" # goes to the end edge which leads to the endpoint

    return "continue"


def print_messages(messages):
    """Function I made to print the messages in a more readable format"""
    if not messages:
        return
    
    for message in messages[-3:]:
        if isinstance(message, ToolMessage):
            print(f"\n🛠️ TOOL RESULT: {message.content}")

graph = StateGraph(AgentState)
graph.add_node("process", process_message)
tool_node = ToolNode(tools=tools)
graph.add_node("tools", tool_node)
graph.add_conditional_edges(
    "tools", 
    should_continue,
    {
        "continue": "process",
        "end": END
    }
)
graph.add_edge(START, "process")
graph.add_edge("process", "tools")

app = graph.compile()

def run_document_agent():
    print("\n ===== DRAFTER =====")
    
    state = {"messages": []}
    
    for step in app.stream(state, stream_mode="values"):
        if "messages" in step:
            print_messages(step["messages"])
    
    print("\n ===== DRAFTER FINISHED =====")

if __name__ == "__main__":
    run_document_agent()