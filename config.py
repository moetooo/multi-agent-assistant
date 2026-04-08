"""Model configuration with fallback chain."""
import os
from dotenv import load_dotenv
load_dotenv()

# Fallback chain - try each until one works
MODEL_FALLBACK_CHAIN = [
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-flash-lite-latest",
]


def get_working_model() -> str:
    """Test models in fallback chain and return the first working one."""
    from google import genai

    api_key = os.environ.get("GOOGLE_API_KEY", "")
    client = genai.Client(api_key=api_key)

    for model_name in MODEL_FALLBACK_CHAIN:
        try:
            print(f"Testing model: {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents="Say hello in one word."
            )
            if response and response.text:
                print(f"✅ Using model: {model_name}")
                return model_name
        except Exception as e:
            print(f"❌ {model_name} failed: {str(e)[:80]}")
            continue

    # Last resort
    fallback = "gemini-1.5-flash"
    print(f"⚠️ All models failed, defaulting to: {fallback}")
    return fallback


# Detect working model at startup
ACTIVE_MODEL = get_working_model()
