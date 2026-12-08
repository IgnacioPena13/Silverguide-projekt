import requests

URL = "https://api.gold-api.com/price/XAG"


def hamta_api():
    url = URL
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        return data
    except requests.HTTPError as e:
        return f"Något gick fel : {e}"
