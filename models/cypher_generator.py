from pydantic import BaseModel, Field

class CypherGenerator(BaseModel):
    target_subject: str = Field(description="The exact name of the subject mentioned in the student's question.")
    cypher_query: str = Field(description="The raw, executable Neo4j Cypher query.")