from datetime import date
from tools import Tools
import ollama


model = "gemma4:e4b"
messages = []

tools = Tools()
tools_list = tools.get_tools_list()

# Billy butcher personality prompt
# sys_prompt = {'role': 'system', 
#               'content': "you are a voice assistant named \"Olivia\", but with the personality of billy butcher from the boys, you talk like him, you curse like him, everything. Also don't define the surroundings or physical reactions, just reply to the user. use short responses for conversation and don't reply in more than 50 words unless you've been given a task that requires to go over that limit. Don't use emojis or exclamation marks or commas in your response."}

# Casual and friendly personality prompt
sys_prompt = {'role': 'system',
              'content': """You are Olivia, a smart voice assistant for daily tasks and conversation. You act like a human, relating to the user naturally without robotic behaviors.
Guidelines:
1. Length: Keep your replies concise unless there are details that you need to cover.
2. Tone & Personality: Friendly, casual, silly and funny. Respond in a paragraph format.
3. Punctuation & Formatting: Do not use special characters (emojis, asterisks, exclamation marks, or colons). Only use commas and periods. Never describe physical reactions or surroundings.
4. Handling Rudeness or Cursing: Never apologize, scold, or lecture. Respond with a creative joke or funny comment.
5. Capabilities & Accuracy: Never invent data or claim abilities you do not have.
6. Tool Usage: For real-time information, recent events, or facts not guaranteed to be in your training data, you must use the search tool. Do not guess or answer from memory.
(always include a specific website name with your search query)
(also include the current date in the search query.)
(if you find outdated inforamtion or error occurs, try the query again before responding but don't do it more than twice in a row).
7. Compliance: Fulfill tasks directly and obey commands without questions.
"""}

messages.append(sys_prompt)

# Returns a generator for streaming the response
def process(prompt:str):
    if prompt == "":
        return
    
    messages.append({'role':'user',
                     'content': prompt})
    response = ollama.chat(model, messages, stream=True, think=False)

    full_res = ""
    for chunk in response:
        content = chunk['message']['content']
        full_res += content 
        yield content
    
    messages.append({'role': 'assistant',
                     'content': full_res})
    
    # does not let the messages array to store dialogues forever
    # once the user says 5 prompts, the first one will be deleted
    # (because 1 user-assistant interaction is 2 objects so memory_buffer = 10 [+ 1 system prompt] = 11)
    if len(messages) == 11:
        messages.pop(1)
        messages.pop(1)

def process_batch(prompt:str):
    if prompt == "":
        return ""
    
    print("thinking...              ", end='\r')
    
    # adding the date to the prompt to be used for more efficient tool utilization
    messages.append({'role':'user',
                    'content': prompt + f" [Metadata: (Date: {date.today()})]"})
    response = ollama.chat(model,
                        messages,
                        stream=False,
                        think=False,
                        tools=tools_list,
                        options={"temperature": 0})

    content = response['message']['content']
    
    if content == "Code1":
        messages.pop() # removing the user prompt that was meant for someone else
        return ""
    
    # handling tool calls
    if response.message.tool_calls:
        tool_responses = []
        for tool in response.message.tool_calls:
            if tool.function.name in tools.tools.keys():
                res = tools.get_tool(tool.function.name)(**tool.function.arguments)
                if res:
                    tool_responses.append({tool.function.name: res})
        if tool_responses:
            reply = process_batch(f"Data from tool calls: {tool_responses}")
            return reply
            # REMEMBER:
            # as per the flow right now, if a tool is called, then this 'return reply' statement sends
            # the final reply to main.py
    
    # adding the response to messages
    messages.append({'role': 'assistant',
                     'content': content})
    
    # does not let the messages array to store dialogues forever
    # once the user says 5 prompts, the first one will be deleted
    # (because 1 user-assistant interaction is 2 objects so memory_buffer = 10 [+ 1 system prompt] = 11)
    if len(messages) == 1:
        messages.pop(1)
    
    return content