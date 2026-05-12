import newspaper
from ddgs.ddgs import DDGS

class Tools:
    def __init__(self):
        self.tools = {
            "search_internet": self.search_internet
        }
        self.tools_list = [self.search_internet]
    
    def get_tools_list(self):
        return self.tools_list
    
    def get_tool(self, tool_name:str):
        return self.tools.get(tool_name)

    def search_internet(self, query:str):
        """
        Search the internet for real-time information, news, or up-to-date facts.
        Args:
            query: The detailed search string to look up on the web.
        Returns:
            A string containing the scraped text from the web results.
        """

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


if __name__ == "__main__":
    tools = Tools()
    res = tools.get_tool("search_internet")("who won the elections in west bengal this year?")
    print(res)