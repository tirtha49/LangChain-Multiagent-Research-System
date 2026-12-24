from src.tools.tools import scrape_url, web_search

url = "https://www.geeksforgeeks.org/machine-learning/10-must-read-machine-learning-research-papers/"

result = scrape_url.invoke({"url": url})

print(result)

# result = web_search.invoke({
#     "query": "Bigg Boss Season 20 winner"
#     }
# )

# print(result)