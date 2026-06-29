import os
from langchain_neo4j import Neo4jGraph

def get_graph():
    NEO4J_URI = os.getenv("NEO4J_URI")
    NEO4J_USER = os.getenv("NEO4J_USER")
    NEO4J_DB = os.getenv("NEO4J_DB")
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
    
    try:
        graph = Neo4jGraph(
            url=NEO4J_URI, 
            username=NEO4J_USER, 
            password=NEO4J_PASSWORD,
            database=NEO4J_DB
        )
        print("✅ Connected to Neo4j AuraDB")
        return graph
    except Exception as e:
        print(f"❌ Neo4j Connection failed: {e}")