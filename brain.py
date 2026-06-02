from system_prompts import Prompts
from datetime import date
from tools import Tools
import ollama


class Brain:
    def __init__(self):
        self._model = ""
        self._thinking_power = False
        self._messages = []
        self._temperature = 0.3
        self._tools = Tools()
        self._tools_list = self._tools.get_tools_list()


    def _get_model_safe(self, model_name:str):
        """
        returns model_name if it exists, otherwise, 
        returns a default model_name.
        """

        models_list = list(ollama.list())[0][1]

        for i in models_list:
            if model_name == i.model:
                print(f"'{model_name}' found!")
                return model_name
        
        default_model = models_list[0].model
        print(f"Couldn't Find '{model_name}'. Using '{default_model}'...")
        return default_model


    def init_model(self, ollama_llm:str, personality:str, thinking=False):
        """
        Loads the data into variables that will be used with the model.
        """

        self._model = self._get_model_safe(ollama_llm)
        self._messages.append(Prompts().get_prompt(personality))
        self._thinking_power = thinking


    def process_batch(self, prompt:str):
        """
        Processes the prompt and returns a reply
        """

        if prompt == "":
            return ""
        
        print("thinking...              ", end='\r')
        
        # adding the date to the prompt to be used for more efficient tool utilization
        self._messages.append({'role':'user',
                        'content': prompt + f" [Metadata: (Date: {date.today()})]"})
        response = ollama.chat(self._model,
                            self._messages,
                            stream=False,
                            think=self._thinking_power,
                            tools=self._tools_list,
                            options={"temperature": self._temperature})
        
        content = response.message.content

        # handling tool calls
        if response.message.tool_calls:
            
            # Adding the tool call request to the messages array
            assistant_req = {
                'role': 'assistant',
                'content': content or "",
                'tool_calls': [
                    {
                        "function": {'name': t.function.name, 'arguments': t.function.arguments}
                    } for t in response.message.tool_calls
                ]
            }
            self._messages.append(assistant_req)

            for tool in response.message.tool_calls:
                if tool.function.name in self._tools.tools.keys():
                    res = self._tools.get_tool(tool.function.name)(**tool.function.arguments)
                    if res:
                        self._messages.append({'role': 'tool', 'content':res, 'name':tool.function.name})

            print("thinking...              ", end='\r')
            response = ollama.chat(self._model,
                            self._messages,
                            stream=False,
                            think=self._thinking_power,
                            tools=self._tools_list,
                            options={"temperature": self._temperature})
            
            content = response.message.content
            
            for msg in self._messages:
                if msg['role'] == 'tool' and msg['name'] == 'search_internet':
                    msg['content'] = "Removed the result to conserve space."


        if "Code1" in content or "Code1." in content:
            return ""
        
        # adding the response to self._messages
        self._messages.append({'role': 'assistant',
                        'content': content})
        
        # does not let the self._messages array to store dialogues forever
        while len(self._messages) > 11:
            # removes the oldest user prompt.
            self._messages.pop(1)
            # removes the corresponding responses.
            
            while len(self._messages) > 1 and self._messages[1]['role'] != 'user':
                self._messages.pop(1)
                

        return content