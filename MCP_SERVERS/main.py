# from fastmcp import FastMCP

# mcp = FastMCP("arith")

# def _as_number(x):
#     return float(x)

# @mcp.tool()
# async def add(a: float, b: float):
#     return _as_number(a) + _as_number(b)

# @mcp.tool()
# async def subtract(a: float, b: float):
#     return _as_number(a) - _as_number(b)

# if __name__ == "__main__":
#     mcp.run()


# from fastmcp import FastMCP

# mcp = FastMCP("arith")   # No banner, no redirection

# @mcp.tool()
# def modulus(a: int, b: int) -> int:
#     return a % b

# if __name__ == "__main__":
#     mcp.run()   # auto-stdio


# main.py — guaranteed MCP-safe
# import sys
# import logging
# from fastmcp import FastMCP

# # ALL logs go to stderr (safe)
# logging.basicConfig(stream=sys.stderr, level=logging.ERROR)

# # Create server (don't pass banner=False — your version doesn't support it)
# mcp = FastMCP("arith")

# @mcp.tool()
# def modulus(a: int, b: int) -> int:
#     return a % b

# if __name__ == "__main__":
#     # MUST NOT PRINT ANYTHING TO STDOUT
#     mcp.run()   # auto handles stdio


# from fastmcp import FastMCP
# import requests

# mcp = FastMCP("arith")  # name is ok, can be anything

# @mcp.tool()
# def modulus(a: int, b: int) -> int:
#     return a % b

# @mcp.tool()
# def live_search(query: str) -> str:
#     """Search the web and return results."""
#     url = "https://api.duckduckgo.com/"
#     params = {
#         "q": query,
#         "format": "json",
#         "no_html": 1,
#         "skip_disambig": 1,
#     }

#     response = requests.get(url, params=params)
#     data = response.json()

#     if "AbstractText" in data and data["AbstractText"]:
#         return data["AbstractText"]

#     if "RelatedTopics" in data:
#         topics = [t["Text"] for t in data["RelatedTopics"] if "Text" in t]
#         return "\n".join(topics[:5])

#     return "No results found."

# if __name__ == "__main__":
#     mcp.run()

from fastmcp import FastMCP
import requests
import os
from dotenv import load_dotenv
import sys

# Load .env
load_dotenv()

mcp = FastMCP("search")

TAVILY_KEY = os.getenv("TAVILY_API_KEY")

@mcp.tool()
def web_search(query: str):
    url = "https://api.tavily.com/search"
    payload = {
        "api_key": TAVILY_KEY,
        "query": query,
        "search_depth": "advanced"
    }
    response = requests.post(url, json=payload).json()
    return response.get("results", response)
   
if __name__ == "__main__":
    mcp.run()



