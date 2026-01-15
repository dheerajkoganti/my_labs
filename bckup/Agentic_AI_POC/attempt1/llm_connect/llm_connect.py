import os
from dotenv import load_dotenv
import google.genai as genai
from google.genai import types



# Load API key from .env file
load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')

# Ensure the API key is available
if not api_key:
    raise ValueError("No API key found. Please check your .env file.")

# Configure the Gemini API client
client = genai.Client(api_key=api_key)

# Example function to query Gemini
def ask_gemini(user_message, system_instruction="You are a helpful assistant."):
    # Generate response using the new API
    response = client.models.generate_content(
        model='gemini-2.0-flash-exp',
        contents=user_message,
        config=types.GenerateContentConfig(
            temperature=0.7,
            system_instruction=system_instruction
        )
    )
    
    return response.text

# Example usage
user = "What is the capital of France?"
response = ask_gemini(user)
print(response)