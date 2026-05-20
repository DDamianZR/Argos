from langgraph.graph import StateGraph, END
from state import AgentState
from nodes.classifier import classify_mode
from nodes.decomposer import decompose_question
from nodes.searcher import parallel_search
from nodes.validator import validate_sources
from nodes.writer import synthesize_report

# Definición del flujo de trabajo
workflow = StateGraph(AgentState)

# Agregar nodos al grafo
workflow.add_node("classifier", classify_mode)
workflow.add_node("decomposer", decompose_question)
workflow.add_node("searcher", parallel_search)
workflow.add_node("validator", validate_sources)
workflow.add_node("writer", synthesize_report)

workflow.set_entry_point("classifier")
workflow.add_edge("classifier", "decomposer")
workflow.add_edge("decomposer", "searcher")
workflow.add_edge("searcher", "validator")

def should_retry_search(state: AgentState) -> str:
    pending = [s for s in state.candidate_sources
               if not s.is_valid and state.retry_counts.get(s.url, 0) < 2]
    if pending and len(state.validated_sources) < 3:
        return "retry"
    return "continue"

workflow.add_conditional_edges(
    "validator",
    should_retry_search,
    {
        "retry": "searcher",
        "continue": "writer"
    }
)

workflow.add_edge("writer", END)

graph = workflow.compile()
