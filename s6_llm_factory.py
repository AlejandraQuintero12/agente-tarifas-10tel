"""s6_llm_factory.py — Helper compartido. Proveedor por LLM_PROVIDER."""
import os
from dotenv import load_dotenv
load_dotenv(override=True)

def crear_llm(temperature=None, max_tokens=None, modelo=None):
    proveedor   = os.getenv("LLM_PROVIDER", "groq").lower()
    temperature = temperature if temperature is not None else float(os.getenv("TEMPERATURE", "0.7"))
    max_tokens  = max_tokens  if max_tokens  is not None else int(os.getenv("MAX_TOKENS", "1024"))
    if proveedor == "claude":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"),
                             model=modelo or os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5"),
                             temperature=temperature, max_tokens=max_tokens)
    if proveedor == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(api_key=os.getenv("GROQ_API_KEY"),
                        model=modelo or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
                        temperature=temperature, max_tokens=max_tokens)
    from langchain_ollama import ChatOllama
    return ChatOllama(model=modelo or os.getenv("OLLAMA_MODEL", "llama3.2"),
                      base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                      temperature=temperature)
