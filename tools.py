from Toolkit import search_internet, open_application

class Tools:
    def __init__(self):
        self.tools = {
            "search_internet": self.search_internet,
            "open_application": self.open_application
        }
        self.tools_list = list(self.tools.values())
    
    def get_tools_list(self):
        return self.tools_list
    
    def get_tool(self, tool_name:str):
        return self.tools.get(tool_name)

    def search_internet(self, query:str):
        """
        Search the internet with a query.
        """
        return search_internet.search_internet(query)
    
    def open_application(self, app_name:str):
        """
        Open a desktop application by name.
        """
        return open_application.open_application(app_name)
    

if __name__ == "__main__":
    tools = Tools()
    res = tools.get_tool("search_internet")("who won the elections in west bengal this year?")
    print(res)