from dotenv import load_dotenv
from json import loads
from os import getenv
import subprocess

load_dotenv()

directories = []

# def load_dirs():
#     i = 1
#     tmp = getenv(f"APP_DIRECTORY_{i}")
#     while tmp != None:
#         directories.append(rf"{tmp}")
#         i+=1
#         tmp = getenv(f"APP_DIRECTORY_{i}")

# # Loading the directories mentioned in .env once
# load_dirs()

def list_applications() -> dict:
    try:
        get_apps_command = 'powershell -NoProfile -Command "Get-StartApps | ConvertTo-Json"'
        raw_output = subprocess.check_output(get_apps_command, shell=True, text=True, encoding="utf-8")

        apps_list = loads(raw_output)
        
        return {app['Name'].lower().strip(): app['AppID'] for app in apps_list if 'Name' in app and 'uninstall' not in app['Name'].lower()}
    except Exception as e:
        print(e)
        return {}
list_applications()