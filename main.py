# URLS = [
#     "https://www.geeksforgeeks.org/nlp/attention-vs-self-attention-in-transformers/",
#     "https://www.geeksforgeeks.org/nlp/nlp-how-tokenizing-text-sentence-words-works/",
#     # "https://www.geeksforgeeks.org/python/python-lemmatization-with-nltk/",
#     # "https://www.geeksforgeeks.org/python/python-word-embedding-using-word2vec/",
#     "http://does-not-exist.invalid/news",
# ]

from models import ArticleState
from nodes.tavily import tavily_node
from nodes.article_fetch import fetch_all_node
from nodes.analyze_article import final_json
from langgraph.graph import StateGraph, START, END
import asyncio

# builder = StateGraph(ArticleState)

# builder.add_node("fetch", fetch_all_node)
# builder.add_node("analyze", final_json)

# builder.add_edge(START, "fetch")
# builder.add_edge("fetch", "analyze")
# builder.add_edge("analyze", END)

# graph = builder.compile()

def error_node(state: ArticleState):
    return {"error": state["error"]}


builder = StateGraph(ArticleState)


builder.add_node(
    "tavily",
    tavily_node
)

builder.add_node(
    "fetch",
    fetch_all_node
)

builder.add_node(
    "analyze",
    final_json
)

builder.add_node(
    "error",
    error_node
)


# Normal path

builder.add_edge(
    START,
    "tavily"
)

builder.add_edge(
    "tavily",
    "fetch"
)

builder.add_edge(
    "fetch",
    "analyze"
)

builder.add_edge(
    "analyze",
    END
)

builder.add_edge(
    "error",
    END
)


graph = builder.compile()

# result = asyncio.run(graph.ainvoke({"query": "Latest AI News"}))