from config import LLM_CLIENT

def create_client():
    if LLM_CLIENT == "ollama":
        from llm.ollama import OllamaClient
        return OllamaClient()

    elif LLM_CLIENT == "openai":
        from llm.openai import OpenAIClient
        return OpenAIClient()

    raise ValueError(
        f"Unsupported LLM provider: {LLM_CLIENT}"
    )
