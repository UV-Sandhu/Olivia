from Toolkit import list_applications
from difflib import get_close_matches
import subprocess

def open_application(app_name:str) -> str:
    print(f"Request to open application: {app_name}")
    app_name = app_name.lower().strip()

    all_apps = list_applications.list_applications()

    if app_name in all_apps:
        app_id = all_apps[app_name]
        subprocess.Popen(f'explorer.exe shell:AppsFolder\\{app_id}', shell=True)
        return f"Launched {app_name}"
    
    all_app_names = list(all_apps.keys())
    closest_matches = get_close_matches(app_name, all_app_names, cutoff=0.5, n=1)

    if closest_matches:
        app_id = all_apps[closest_matches[0]]
        subprocess.Popen(f'explorer.exe shell:AppsFolder\\{app_id}', shell=True)
        return f"Couldn't find {app_name} but Launched {closest_matches[0]}."
    
    return "App not found in system."