from typing import TypedDict
from langgraph.graph import StateGraph, END

# Define the state structure
class WorkflowState(TypedDict):
    message: str
    step_count: int
    results: list

# Dummy node that does nothing yet
def dummy_node(state: WorkflowState) -> WorkflowState:
    """Placeholder node for future quantum optimization logic"""
    print(f"[Dummy Node] Processing state: {state}")
    
    return {
        **state,
        "message": f"Processed by dummy node",
        "step_count": state.get("step_count", 0) + 1
    }

# Build the graph
def create_workflow():
    workflow = StateGraph(WorkflowState)
    
    # Add our dummy node
    workflow.add_node("dummy", dummy_node)
    
    # Set entry point
    workflow.set_entry_point("dummy")
    
    # End after dummy node
    workflow.add_edge("dummy", END)
    
    return workflow.compile()   

# Test function
def test_workflow():
    app = create_workflow()
    
    initial_state: WorkflowState = {
        "message": "Hello from LangGraph!",
        "step_count": 0,
        "results": []
    }
    
    result = app.invoke(initial_state)
    print("Workflow result:", result)

if __name__ == "__main__":
    test_workflow()