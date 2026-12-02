import os, json, ast
from models import ArticleState
from langgraph.types import Command
from dotenv import load_dotenv
from langchain_tavily import TavilySearch

load_dotenv()
def tavily_node(state: ArticleState):

    try:

        tool = TavilySearch(max_results=6, topic="news", time_range="week")
        response = tool.invoke({"query": state["query"]})
        results = response["results"]
        print("Start")
        
        ### Free Local 
        # with open("extra/tavily_results.json", "r", encoding="utf-8") as f:  # TEST
        #         try:
        #             results = json.load(f)
        #         except:
        #             results= ast.literal_eval(f) # not that necessary here 
            
        print(results[1]["url"])
        # Save Tavily results before sending
        # anything to our fetch/LLM pipeline.
        with open("extra/tavily_results.json","w",encoding="utf-8") as f:
            json.dump(results,f,indent=2,ensure_ascii=False)

        urls = [result["url"] for result in results]

        return {"tavily_results": results, "urls": urls}

    except Exception as e:

        return Command(update={"error": f"Tavily search failed: {e}"},goto="error")
