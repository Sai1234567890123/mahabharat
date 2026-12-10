import os
import subprocess
import winreg

def set_user_env(name, value):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment", 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, value)
        return True
    except Exception as e:
        return False

def main():
    # Set non-secret variables
    set_user_env("GCP_PROJECT_ID", "aiautomationplatform")
    set_user_env("GOOGLE_CLOUD_LOCATION", "us-central1")
    set_user_env("GEMINI_MODEL_ID", "gemini-2.5-pro")

    # Get gh token silently and set GITHUB_TOKEN if available
    try:
        proc = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True)
        token = proc.stdout.strip()
        if token:
            set_user_env("GITHUB_TOKEN", token)
    except Exception:
        pass

if __name__ == "__main__":
    main()
