import os
import sys

def check_env():
    # In Windows, check os.environ, and also check Windows registry if winreg is available
    user_env = {}
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
            index = 0
            while True:
                try:
                    name, value, _ = winreg.EnumValue(key, index)
                    user_env[name] = value
                    index += 1
                except OSError:
                    break
    except Exception:
        pass

    vars_to_check = [
        "GCP_PROJECT_ID",
        "GOOGLE_CLOUD_LOCATION",
        "GEMINI_MODEL_ID",
        "GEMINI_API_KEY",
        "GITHUB_TOKEN"
    ]

    print("--- Environment Variables Check ---")
    for var in vars_to_check:
        val = os.environ.get(var) or user_env.get(var)
        status = "set" if val and str(val).strip() else "unset"
        print(f"{var}: {status}")

if __name__ == "__main__":
    check_env()
