import os
from typing import Annotated, Sequence, TypedDict
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage, SystemMessage
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

load_dotenv()

# This is the global variable to store document content
document_content = ""


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


@tool
def update(content: str) -> str:
    """Updates the document with the provided content."""
    global document_content
    document_content = content
    return f"Document has been updated successfully! The current content is:\n{document_content}"


@tool
def save(filename: str) -> str:
    """Save the current document to a text file and finish the process.

    Args:
        filename: Name for the text file.
    """
    if not filename.endswith(".txt"):
        filename = f"{filename}.txt"

    try:
        # utf-8 so Hebrew (or any non-English text) is saved correctly
        with open(filename, "w", encoding="utf-8") as file:
            file.write(document_content)
        print(f"\n💾 Document has been saved to: {filename}")
        return f"Document has been saved successfully to '{filename}'."

    except Exception as e:
        return f"Error saving document: {str(e)}"


tools = [update, save]

# Which Ollama model to use. Default is llama3.2; override it at launch, e.g.:
#   OLLAMA_MODEL=qwen2.5:7b uv run python Drafter.py
# (the model must support tools and be pulled first: ollama pull qwen2.5:7b)
MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2")

model = ChatOllama(model=MODEL_NAME).bind_tools(tools)


def our_agent(state: AgentState) -> AgentState:
    system_prompt = SystemMessage(content=f"""
    You are Drafter, a helpful writing assistant. You are going to help the user update and modify documents.

    - If the user wants to create, update or modify content, use the 'update' tool with the complete updated content.
    - Use the 'save' tool ONLY when the user explicitly asks to save or finish.
    - Make sure to always show the current document state after modifications.

    The current document content is:
    {document_content}
    """)

    # If the last message is a tool result, the AI should react to it first
    # (no new user input needed). Otherwise, ask the user what to do.
    messages = list(state["messages"])
    new_messages = []
    if not messages or not isinstance(messages[-1], ToolMessage):
        user_input = input("\nWhat would you like to do with the document? ")
        print(f"\n👤 USER: {user_input}")
        new_messages.append(HumanMessage(content=user_input))

    response = model.invoke([system_prompt] + messages + new_messages)

    if response.content:
        print(f"\n🤖 AI: {response.content}")
    if response.tool_calls:
        print(f"🔧 USING TOOLS: {[tc['name'] for tc in response.tool_calls]}")

    # Return ONLY the new messages - the add_messages reducer appends them to the state
    return {"messages": new_messages + [response]}


def route_after_agent(state: AgentState) -> str:
    """After the agent: if it asked for tools, run them; otherwise go back for more user input."""
    last_message = state["messages"][-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    return "agent"


def should_continue(state: AgentState) -> str:
    """After the tools: end if the 'save' tool just ran successfully, otherwise continue."""
    # Look only at the tool results of the latest round (stop at the AI message that called them)
    for message in reversed(state["messages"]):
        if not isinstance(message, ToolMessage):
            break
        if message.name == "save" and not str(message.content).startswith("Error"):
            return "end"
    return "continue"


def print_messages(messages):
    """Print the tool results in a readable format"""
    for message in messages:
        if isinstance(message, ToolMessage):
            print(f"\n🛠️ TOOL RESULT: {message.content}")


graph = StateGraph(AgentState)

graph.add_node("agent", our_agent)
graph.add_node("tools", ToolNode(tools))

graph.set_entry_point("agent")

graph.add_conditional_edges(
    "agent",
    route_after_agent,
    {
        "tools": "tools",
        "agent": "agent",
    },
)

graph.add_conditional_edges(
    "tools",
    should_continue,
    {
        "continue": "agent",
        "end": END,
    },
)

app = graph.compile()


def run_document_agent():
    print(f"\n ===== DRAFTER ({MODEL_NAME}) =====")
    print("\n🤖 AI: Hi! I'm Drafter. What document would you like to create?")

    state = {"messages": []}
    printed = 0  # how many messages we already printed

    for step in app.stream(state, stream_mode="values", config={"recursion_limit": 100}):
        if "messages" in step:
            print_messages(step["messages"][printed:])
            printed = len(step["messages"])

    print("\n ===== DRAFTER FINISHED =====")


if __name__ == "__main__":
    run_document_agent()
