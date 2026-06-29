from pydantic import Field
from typing import TypedDict, List

class AgentState(TypedDict):
    query: str
    target_subject: str = Field(default="") 
    route: str = Field(default="")
    unlocked_subjects: List[str] = Field(default=[])
    teacher_reviews: List[str] = Field(default=[]) 
    final_response: str = Field(default="") 