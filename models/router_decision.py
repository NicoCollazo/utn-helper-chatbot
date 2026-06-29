from pydantic import BaseModel, Field

class RouteDecision(BaseModel):
    route: str = Field(description="Must be 'KG' if asking about curriculum/prerequisites, or 'RAG' if asking about teacher opinions/reviews.")