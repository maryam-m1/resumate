from functools import lru_cache

from langgraph.graph import END, START, StateGraph

from app.workflow.nodes.cover_letter import cover_letter_node
from app.workflow.nodes.jd_analyzer import jd_analyzer_node
from app.workflow.nodes.matching import matching_node
from app.workflow.nodes.resume_improvement import resume_improvement_node
from app.workflow.nodes.resume_parser import resume_parser_node
from app.workflow.nodes.skill_gap import skill_gap_node
from app.workflow.nodes.skill_normalizer import skill_normalizer_node
from app.workflow.state import ResumateState


def choose_start(state: ResumateState) -> str:
    if state.get("matchResult") and state.get("coverLetterRequested"):
        return "cover_letter"
    return "resume_parser"


def after_parsing(state: ResumateState) -> str:
    return "jd_analyzer" if state.get("jobText") else END


def after_improvement(state: ResumateState) -> str:
    return "cover_letter" if state.get("coverLetterRequested") else END


@lru_cache
def get_graph():
    graph = StateGraph(ResumateState)
    graph.add_node("resume_parser", resume_parser_node)
    graph.add_node("jd_analyzer", jd_analyzer_node)
    graph.add_node("skill_normalizer", skill_normalizer_node)
    graph.add_node("matching", matching_node)
    graph.add_node("skill_gap", skill_gap_node)
    graph.add_node("resume_improvement", resume_improvement_node)
    graph.add_node("cover_letter", cover_letter_node)

    graph.add_conditional_edges(START, choose_start, ["resume_parser", "cover_letter"])
    graph.add_conditional_edges("resume_parser", after_parsing, ["jd_analyzer", END])
    graph.add_edge("jd_analyzer", "skill_normalizer")
    graph.add_edge("skill_normalizer", "matching")
    graph.add_edge("matching", "skill_gap")
    graph.add_edge("skill_gap", "resume_improvement")
    graph.add_conditional_edges("resume_improvement", after_improvement, ["cover_letter", END])
    graph.add_edge("cover_letter", END)
    return graph.compile()
