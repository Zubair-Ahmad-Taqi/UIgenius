import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('.env')

api_key = os.getenv('GEMINI_API_KEY')
print(f"API Key loaded: {'Yes' if api_key else 'No'}")

if api_key:
    # First, let's list available models
    list_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    
    try:
        response = requests.get(list_url, timeout=30)
        print(f"List Models Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("Available models:")
            for model in result.get('models', []):
                name = model.get('name', '')
                if 'generateContent' in model.get('supportedGenerationMethods', []):
                    print(f"  - {name}")
        else:
            print(f"Failed to list models: {response.text}")
            
    except Exception as e:
        print(f"Error listing models: {e}")
        
    # Test with gemini-2.5-flash (available)
    print("\nTesting with gemini-2.5-flash:")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    
    payload = {
        "contents": [{
            "parts": [{
                "text": "Hello, can you respond with just 'Hello World'?"
            }]
        }]
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result:
                print("✅ Gemini API is working!")
                print(f"Response: {result['candidates'][0]['content']['parts'][0]['text']}")
            else:
                print("❌ No candidates in response")
        else:
            print(f"❌ API call failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
else:
    print("❌ No API key found")