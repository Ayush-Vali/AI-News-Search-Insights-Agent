from models import ArticleState,ArticleInput
import httpx, asyncio, json
from bs4 import BeautifulSoup
from langgraph.types import Command

# ---------- Part 2: fetch ----------
def clean_html(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
        tag.decompose()                      # throw away menus, scripts, etc.
    return soup.get_text(" ", strip=True)    # keep only the visible text


async def fetch_article(client, url):
    try:
        response = await client.get(url, timeout=10.0, follow_redirects=True)
        response.raise_for_status()
        return ArticleInput(url=url, content=clean_html(response.text), fetch_status="success")
    
    except httpx.TimeoutException:
        return ArticleInput(url=url, content="", fetch_status="failed", error="timeout")

    except httpx.HTTPStatusError as e:
        return ArticleInput(url=url,content="", fetch_status="failed", error=f"HTTP {e.response.status_code}")

    except httpx.RequestError:
        return ArticleInput(url=url, content="", fetch_status="failed", error="network error")

async def fetch_all_node(state: ArticleState):

    async with httpx.AsyncClient() as client:
        tasks = [fetch_article(client, url) for url in state["urls"]]
        articles= await asyncio.gather(*tasks) # to return list from coroutine objec lst
    
    with open("extra/asyncClientFetch.json", "w") as f:
        json.dump([article.model_dump() for article in articles], f, indent=2) 
    print("saved")
    
    return {"articles": articles}
    # except Exception as e:

    #     return Command( update={"error": str(e)}, goto="error")

