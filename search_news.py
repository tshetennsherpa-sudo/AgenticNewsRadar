import requests
from langchain.tools import tool
import os
from dotenv import load_dotenv

load_dotenv()


SERPER_API_KEY = os.getenv("SERPER_API_KEY")

# @tool("search_news", return_direct=True)
def search_news(query: str) -> str:
    """Search for news articles using the Serper API.
    Args:
        query (str): The search query for news articles.
    """
    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "q": query,
        "num": 5
    }
    response = requests.post("https://google.serper.dev/news", headers=headers, json=payload)
    if response.status_code == 200:
        data = response.json()
        news_results = []
        for item in data.get("news", []):
            title = item.get("title", "")
            snippet = item.get("snippet", "")
            source = item.get("source", "")
            date = item.get("date", "")
            news_results.append(f"Title: {title}\nSource: {source}\nDate: {date}\nSummary: {snippet}\n")
        return "\n".join(news_results)
    else:
        return f"Error: {response.status_code} - {response.text}"

if __name__ == "__main__":
    print(search_news("Tesla technology news"))