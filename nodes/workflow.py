from typing import Any, Dict

from models.agent_state import AgentState
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import StrOutputParser
from nodes.query_knowledge_graph import query_knowledge_graph
from nodes.query_vector_db import query_vector_db
from nodes.router import decide_next_step, router_node
from services.llm import get_llm


def generate_answer(state: AgentState) -> Dict[str, Any]:
    print("--- GENERATING FINAL ANSWER ---")
    
    try:
        print(state.values())
        prompt = f"""
        You are an academic advisor chatbot for UTN students. 
        Based on the student's situation, use the official curriculum rules and student opinions provided to give a clear, helpful recommendation.
        
        Student Query: {state.get('query', '')}
        Official Curriculum Path: The subject {state.get('target_subject', 'N/A')} unlocks: {', '.join(state.get('unlocked_subjects', [])) if state.get('target_subject') else "N/A"}.
        Student Opinions on Teachers (from Database):
        {chr(10).join(state.get('teacher_reviews', []))}
        
        Provide your answer in Spanish, keeping a professional, short answer format. Avoid repeating the student's question. Focus on actionable advice and next steps.
        """
        
        llm = get_llm()
        
        chain = llm | StrOutputParser()
        
        response = chain.invoke([HumanMessage(content=prompt)])
        return {"final_response": response}
    except Exception as e:
        print(f"Error in answer generation: {e}")


def get_app():

    workflow = StateGraph(AgentState)

    workflow.add_node("Router", router_node)
    workflow.add_node("KG_Retriever", query_knowledge_graph)
    workflow.add_node("Vector_Retriever", query_vector_db)
    workflow.add_node("LLM_Generator", generate_answer)

    workflow.set_entry_point("Router")

    workflow.add_conditional_edges(
        "Router",
        decide_next_step,
        {
            "KG_Retriever": "KG_Retriever",
            "Vector_Retriever": "Vector_Retriever",
            "LLM_Generator": "LLM_Generator"
        }
    )

    workflow.add_edge("KG_Retriever", "LLM_Generator")
    workflow.add_edge("Vector_Retriever", "LLM_Generator")

    workflow.add_edge("LLM_Generator", END)

    app = workflow.compile()
    return app