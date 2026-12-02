from typing import TypedDict, List,Annotated,Optional, Literal
from pydantic import BaseModel  , Field
import operator

class ArticleInput(BaseModel):
    url: str
    content: str
    fetch_status: str
    error: Annotated[Optional[str],Field(default=None)]
    
class LLMArticleInsight(BaseModel):
    title: str = Field(..., description="Article title")
    summary: str = Field(...,description="Concise 2-3 sentence summary of the article")
    topics: List[str] = Field(...,description="3 to 5 important topics")
    urgency_score: int = Field(...,ge=1,le=10,description="How relevant the article is to the user's query. "
                "1 = unrelated, 10 = directly and substantially related.")
    category: Literal["Tech", "Business", "Health", "Other"]

class ArticleState(TypedDict):
    urls: List[str]
    articles: List[ArticleInput]
    insights: List[dict]
    query: str
    tavily_results: list # just cause whyy not 
    error: Optional[str]


