import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.llms import Ollama

load_dotenv()

def get_llm(force_offline: bool = False):
    llm, _ = get_llm_with_info(force_offline=force_offline)
    return llm

def get_llm_with_info(force_offline: bool = False):
    """
    Returns (llm_instance, origin_string). 
    Primary: OpenRouter (Online)
    Backup: Ollama (Local)
    """
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    
    if not force_offline and api_key and "your_openai_api_key_here" not in api_key:
        try:
            # Using openrouter/auto to let the provider pick the best available model
            llm = ChatOpenAI(
                model_name="openrouter/auto",
                openai_api_key=api_key,
                openai_api_base=base_url,
                default_headers={
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "SCRIA Dashboard"
                }
            )
            return llm, "Online Intelligence (OpenRouter)"
        except Exception as e:
            print(f"--- FAILED TO INITIALIZE ONLINE LLM: {e} ---")
    
    # Fallback/Default: Local Ollama
    local_url = os.getenv("LOCAL_MODEL_URL", "http://127.0.0.1:11434")
    llm = Ollama(model="mistral", base_url=local_url)
    origin = "Local Secure Intelligence (Mistral Forced)" if force_offline else "Local Secure Intelligence (Ollama fallback)"
    return llm, origin
