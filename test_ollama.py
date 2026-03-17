import ollama
import os
from dotenv import load_dotenv

load_dotenv()

def test_ollama():
    model = os.getenv("OLLAMA_MODEL", "llama3.2")
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    print(f"Testing Ollama at {host} with model {model}...")
    try:
        client = ollama.Client(host=host)
        response = client.generate(model=model, prompt="Hello, are you there?", options={"max_tokens": 10})
        print("Success!")
        print(f"Response: {response['response']}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_ollama()
