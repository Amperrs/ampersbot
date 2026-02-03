from time import time
import requests
import json
import pickle

EPOCH: float = None
MEMBER_EXPERIENCE: dict[int] = pickle.load(open("assets/rankings.pkl", "rb"))

def save_data():
    with open("assets/rankings.pkl", "wb") as f:
        pickle.dump(MEMBER_EXPERIENCE, f)

def cat_fact() -> str:
    return json.loads(requests.get("https://catfact.ninja/fact").content)['fact']