import os
import json
from pathlib import Path
from dotenv import load_dotenv

# Project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load .env if present (for local development)
load_dotenv(PROJECT_ROOT / ".env")

def load_credentials(cli_username=None, cli_password=None):
    """
    Load credentials in order of priority:
    1. CLI args (--username/--password)
    2. Environment variables (Jenkins secrets / .env)
    3. configfiles/credentials.json (local fallback)
    Returns a dictionary like:
    {
        "admin": {"username": "...", "password": "..."},
        "master": {"username": "...", "password": "..."}
    }
    """
    # 1. CLI args (highest priority) → only for admin, master uses JSON/env
    if cli_username and cli_password:
        return {
            "admin": {"username": cli_username, "password": cli_password},
            "master": load_credentials_from_json_or_env()["master"]
        }

    # 2 & 3. Env vars or JSON fallback
    return load_credentials_from_json_or_env()


def load_credentials_from_json_or_env():
    """
    Helper: load full admin+master credentials from env or JSON.
    """
    cred_file = PROJECT_ROOT / "configfiles" / "credentials.json"
    creds = {}

    if cred_file.exists():
        with open(cred_file, "r", encoding="utf-8") as f:
            creds_json = json.load(f)
            # map to standard keys
            creds["admin"] = {
                "username": creds_json["admin"].get("WEB_USERNAME"),
                "password": creds_json["admin"].get("WEB_PASSWORD")
            }
            creds["master"] = {
                "username": creds_json["master"].get("WEB_USERNAME"),
                "password": creds_json["master"].get("WEB_PASSWORD")
            }
        return creds

    # fallback to env vars if JSON not found
    creds["admin"] = {
        "username": os.getenv("WEB_USERNAME"),
        "password": os.getenv("WEB_PASSWORD")
    }
    creds["master"] = {
        "username": os.getenv("MASTER_WEB_USERNAME"),
        "password": os.getenv("MASTER_WEB_PASSWORD")
    }

    if not creds["admin"]["username"] or not creds["master"]["username"]:
        raise RuntimeError(
            " Credentials not found. Pass CLI args, env vars, or create configfiles/credentials.json"
        )
    return creds


# def load_credentials(cli_username=None, cli_password=None):
#     """
#     Load credentials in order of priority:
#     1. CLI args (--username/--password)
#     2. Environment variables (Jenkins secrets / .env)
#     3. utilities/../configfiles/credentials.json (local fallback)
#     """
#
#     # 1. CLI args (highest priority)
#     if cli_username and cli_password:
#         return {"username": cli_username, "password": cli_password}
#
#     # 2. Env vars (Jenkins/GitHub secrets or .env file)
#     username = os.getenv("WEB_USERNAME")
#     password = os.getenv("WEB_PASSWORD")
#
#     if username and password and username != "your_local_user":
#         return {"username": username, "password": password}
#
#     # 3. Fallback → credentials.json
#     cred_file = PROJECT_ROOT / "configfiles" / "credentials.json"
#     if cred_file.exists():
#         with open(cred_file, "r", encoding="utf-8") as f:
#             creds = json.load(f)
#             return {
#                 "username": creds.get("WEB_USERNAME"),
#                 "password": creds.get("WEB_PASSWORD"),
#             }
#
#     raise RuntimeError(
#         "❌ Credentials not found. Pass --username/--password, "
#         "set WEB_USERNAME/WEB_PASSWORD env vars, "
#         "or create configfiles/credentials.json"
#     )
