from Toolkit import list_applications
from os import startfile
from os import system as cmd
from difflib import get_close_matches

def open_application(app_name:str) -> str:
    app_name = app_name.lower().strip()

    # Windows Specific commands for system apps
    system_apps = {
            "settings": "start ms-settings:",
            "file explorer": "start explorer",
            "explorer": "start explorer",
            "task manager": "start taskmgr",
            "control panel": "start control",
            "command prompt": "start cmd",
            "cmd": "start cmd",
            "notepad": "start notepad",
            "calculator": "start calc"
        }
    
    if app_name in system_apps:
        cmd(system_apps[app_name])
        return f"Launched {app_name}."
    
    # All non-system apps that are in start menu
    installed_apps = list_applications.list_applications()
    
    if app_name in installed_apps:
        startfile(installed_apps[app_name])
        return f"Launched {app_name}."
    
    # if not found in any list, we try pattern matching to find if there's anything with a similar name
    all_apps = list(list(system_apps.keys()) + list(installed_apps.keys()))
    closest_matches = get_close_matches(app_name, all_apps, cutoff=0.7)

    if closest_matches:
        if closest_matches[0] in system_apps:
            cmd(system_apps[closest_matches[0]])
        if closest_matches[0] in installed_apps:
            startfile(installed_apps[closest_matches[0]])
        return f"Couldn't find {app_name} but Launched {closest_matches[0]}."
    
    return "App not found in system."