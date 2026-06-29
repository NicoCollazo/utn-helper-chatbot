from typing import Any, Dict

from models.agent_state import AgentState
from services.local_vector_db import get_vector_db


def query_vector_db(state: AgentState) -> Dict[str, Any]:
    print("--- QUERYING LIVE VECTOR DB (RAG) ---")
    query = state.get("query", "")
    unlocked = state.get("unlocked_subjects", [])
    
    search_query = f"{query} Materias: {', '.join(unlocked)}"
    
    vector_db = next(get_vector_db())
    relevant_docs = vector_db.similarity_search(search_query, k=3)
    
    reviews = [doc.page_content for doc in relevant_docs]
    
    return {"teacher_reviews": reviews}