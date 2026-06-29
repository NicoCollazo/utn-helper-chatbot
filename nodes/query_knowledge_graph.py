from typing import Any, Dict

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from models.agent_state import AgentState
from models.cypher_generator import CypherGenerator
from services.graph import get_graph
from services.llm import get_llm

def query_knowledge_graph(state: AgentState) -> Dict[str, Any]:
    print("--- GENERATING CYPHER WITH LLM ---")
    query = state["query"]
    
    schema = """
    Node properties:
    - Materia {id: STRING} (The name of the subject)
    
    Relationship properties:
    - (:Materia)-[:REQUIERE]->(:Materia) 
    Note: The REQUIERE relationship points FROM the prerequisite TO the subject it unlocks.
    """
    
    parser = JsonOutputParser(pydantic_object=CypherGenerator)
    
    prompt = ChatPromptTemplate.from_template(
        "You are a Neo4j Cypher expert. Convert the student's question into a Cypher query based on this schema:\n"
        "{schema}\n\n"
        "Rules:\n"
        "1. If they ask what they can take next, find nodes that [:REQUIERE] the passed subject.\n"
        "2. If they ask for prerequisites, find nodes that the target subject [:REQUIERE].\n"
        "3. Always RETURN the 'id' property of the result node (e.g., RETURN next.id).\n\n"
        "{format_instructions}\n"
        "Question: {question}"
    )
    
    cypher_chain = prompt | get_llm() | parser
    
    try:
        result = cypher_chain.invoke({
            "schema": schema, 
            "format_instructions": parser.get_format_instructions(),
            "question": query
        })
        
        subject = result["target_subject"]
        generated_cypher = result["cypher_query"]
        print(f"Generated Cypher: {generated_cypher}")
        
        db_result = get_graph().query(generated_cypher)
        
        unlocked_list = [list(record.values())[0] for record in db_result]
        
    except Exception as e:
        print(f"Error in LLM Cypher generation or execution: {e}")
        subject = "Error"
        unlocked_list = []
        
    return {
        "target_subject": subject,
        "unlocked_subjects": unlocked_list
    }