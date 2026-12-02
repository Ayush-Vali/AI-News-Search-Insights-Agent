import os, asyncio, json, ast
from models import ArticleState,LLMArticleInsight
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langgraph.types import Command
from langchain_groq import ChatGroq
# LLM 
model = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature = 0.2
)
# llm = HuggingFaceEndpoint(
#     # repo_id="deepseek-ai/DeepSeek-V3.2",
#     repo_id="Qwen/Qwen3.8-27B:cerebras",
#     # repo_id="meta-llama/Llama-3.3-70B-Instruct",
#     huggingfacehub_api_token=os.getenv("HF_TOKEN"),
#     temperature=0.2,
# )
# model = ChatHuggingFace(llm=llm)

### Using outputparser
parser = PydanticOutputParser(pydantic_object=LLMArticleInsight)
prompt1 = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are a news analyst.

The user searched for a specific topic/query. Your job is to analyze the given
article in relation to that query.

Your `urgency_score` must actually represent RELEVANCE to the user's query,
not how urgent the news itself is.

Scoring:
- 9-10: The article is directly about the user's query and provides substantial
       information specifically related to it.
- 7-8: The article is strongly related to the query, but not entirely focused
       on it.
- 4-6: The article has some meaningful connection to the query, but the query
       is not a major focus.
- 1-3: The article has little connection to the query.
- 1: The article is essentially unrelated.

Do not give a high score merely because the article is important, recent,
or contains a keyword from the query. Judge the actual meaning and context.

Summarize the article accurately and identify its main topics.

{format_instructions}"""
    ),
    (
        "human",
        """User query:
{userQuery}

Article:
{article}"""
    ),
]).partial(
    format_instructions=parser.get_format_instructions()
)
# Simple Prompt with no way to score
# prompt1 = ChatPromptTemplate.from_messages([
#     ("system", "You are a news analyst. Summarise the article.\n{format_instructions}"),
#     ("human", "Article:\n{article}"),
# ]).partial(format_instructions=parser.get_format_instructions())

### Using with_structured_output(jsonschema)
# smodel = model.with_structured_output(LLMArticleInsight.model_json_schema())


# use model OR smodel as per schema needed
async def analyze_article(article,state):

    insight = await (prompt1 | model | parser).ainvoke({"article": article.content[:500],"userQuery":state["query"]})
    # LLMArticleInsight.model_validate(insight) # if used smodel
    print("done:", article.url)
    return insight.model_dump()  



async def final_json(state: ArticleState):

    try: 
        # group them without awaiting
        good_articles = [article for article in state["articles"] if article.fetch_status == "success"]

        if not good_articles:
            return Command(update={"error": "All articles failed to fetch."}, goto="error")

        cor = [analyze_article(article,state) for article in good_articles]
        insights = await asyncio.gather(*cor)
        insights = sorted(insights, key=lambda x: x['urgency_score'], reverse=True)
        
        with open("final_insights.json", "w", encoding="utf-8") as f:  # Extra
            json.dump(insights, f, indent=2)
        return {"insights": insights}

    except Exception as e:
        return Command(update={"error": str(e)}, goto="error" )


## ASYNC Local free
# async def final_json(state: ArticleState):

#     with open("final_insights.json", "r", encoding="utf-8") as f:  # TEST
#             try:
#                 results = json.load(f)
#             except:
#                 results= ast.literal_eval(f) # not that necessary here 
        
#     return {"insights": results}
