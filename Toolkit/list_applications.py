from os import walk, getenv, path
from dotenv import load_dotenv

load_dotenv()

directories = []

def load_dirs():
    i = 1
    tmp = getenv(f"APP_DIRECTORY_{i}")
    while tmp != None:
        directories.append(rf"{tmp}")
        i+=1
        tmp = getenv(f"APP_DIRECTORY_{i}")

# Loading the directories mentioned in .env once
load_dirs()

def list_applications() -> dict:
    installed_apps = {}
    for dir in directories:
        for root, dirs, files in walk(dir):
            for file in files:
                # if "whatsapp" in file.lower():
                if file.endswith(".lnk") or file.endswith(".url"):
                    if "uninstall" in file.lower():
                        continue
                    installed_apps[path.splitext(file)[0].lower()] = path.join(root, file)
    
    return installed_apps