import os
from dotenv import load_dotenv

load_dotenv()

from src.core.llm_provider import create_provider


def main():
    provider_name = os.getenv("DEFAULT_PROVIDER", "local")
    default_model = os.getenv("DEFAULT_MODEL")
    provider = create_provider(provider_name, model_name=default_model)

    prompt = input("Enter a chatbot prompt: ")
    print("\n--- Sending prompt to LLM provider ---\n")

    result = provider.generate(prompt)
    print("Chatbot response:\n")
    print(result.get("content", ""))
    print("\n--- Usage ---")
    print(result.get("usage", {}))
    print(f"Latency: {result.get('latency_ms', 0)} ms")


if __name__ == "__main__":
    main()
