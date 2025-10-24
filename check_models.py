import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure API key
api_key = os.getenv('API_KEY')
genai.configure(api_key=api_key)

print("Available Gemini models:")
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"  - {model.name}")

print("\nTesting a simple generation:")
try:
    # Try with a known model name
    model = genai.GenerativeModel('gemini-pro')
    response = model.generate_content('Hello, respond with just "working"')
    print(f"Test response: {response.text}")
except Exception as e:
    print(f"Error with gemini-pro: {e}")
    try:
        # Try alternative model name
        model = genai.GenerativeModel('models/gemini-pro')
        response = model.generate_content('Hello, respond with just "working"')
        print(f"Test response: {response.text}")
    except Exception as e2:
        print(f"Error with models/gemini-pro: {e2}")