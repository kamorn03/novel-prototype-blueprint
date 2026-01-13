import requests
try:
    resp = requests.get('http://localhost:11434/api/tags')
    if resp.status_code == 200:
        models = [m['name'] for m in resp.json()['models']]
        print("Ollama Server: UP")
        print(f"Available Models: {models}")
        if "llama3.2:3b" in models:
            print("Required Model (llama3.2:3b): FOUND")
        else:
            print("Required Model (llama3.2:3b): MISSING")
    else:
        print(f"Ollama Server returned status: {resp.status_code}")
except Exception as e:
    print(f"Ollama Connection Failed: {e}")
