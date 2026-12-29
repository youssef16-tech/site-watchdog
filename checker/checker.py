import requests

try:
    answer = requests.get("https://example.com", timeout=5)
    print("answered:", answer.status_code)
except requests.RequestException as problem:
    print("nobody answered:", problem)
