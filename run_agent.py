import os
from dotenv import load_dotenv

load_dotenv()

from src.core.llm_provider import create_provider
from src.agent.agent import ReActAgent
from src.tools.server_log import search_rentals_tool, calculate_stay_tool


def main():
    provider_name = os.getenv("DEFAULT_PROVIDER", "local")
    default_model = os.getenv("DEFAULT_MODEL")
    provider = create_provider(provider_name, model_name=default_model)

    tools = [search_rentals_tool, calculate_stay_tool]
    agent = ReActAgent(llm=provider, tools=tools, max_steps=5)

    print("ReAct Agent runner")
    print("Using provider:", provider_name)
    prompt = input("Enter an agent question: ")
    print("\n--- Running the agent ---\n")

    final_answer = agent.run(prompt)
    print("\n--- Final Answer ---\n")
    print(final_answer)


if __name__ == "__main__":
    main()
