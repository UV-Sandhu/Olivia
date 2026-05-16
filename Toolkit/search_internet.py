import newspaper
from ddgs.ddgs import DDGS

def search_internet(query):
    print(f"searching the internet... {query}", end='\r')
    results = DDGS().text(query=query, max_results = 3)
    data = []
    for result in results:
        url = result.get('href')
        try:
            content = newspaper.article(url)
            if content.text and len(content.text) > 200:
                # data.append(content.text[:1000].replace("\n", " "))
                return content.text[:2000]
        except Exception as e:
            continue
    if data:
        return data
    return "Error: Try again."