"""Quick test script to verify Groq and Gemini API connectivity."""
import requests
import os
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

print("=" * 60)
print("  WIZARD - API Connectivity Test")
print("=" * 60)

# ---- Test 1: Groq API ----
print("\n[1/2] Testing GROQ API...")
print(f"  Key: {GROQ_API_KEY[:8]}...{GROQ_API_KEY[-4:]}" if len(GROQ_API_KEY) > 12 else "  Key: NOT SET")

try:
    resp = requests.post(
        'https://api.groq.com/openai/v1/chat/completions',
        headers={
            'Authorization': f'Bearer {GROQ_API_KEY}',
            'Content-Type': 'application/json'
        },
        json={
            'model': 'llama-3.1-8b-instant',
            'messages': [
                {'role': 'system', 'content': 'You are Wizzy, a helpful e-commerce assistant. Reply in 1 sentence.'},
                {'role': 'user', 'content': 'Hello'}
            ],
            'max_tokens': 50,
            'temperature': 0.7
        },
        timeout=15
    )
    
    if resp.status_code == 200:
        data = resp.json()
        reply = data['choices'][0]['message']['content']
        model = data.get('model', 'unknown')
        print(f"  [OK] GROQ API: WORKING")
        print(f"  Model: {model}")
        print(f"  Response: {reply}")
    else:
        print(f"  [FAIL] GROQ API: HTTP {resp.status_code}")
        print(f"  Error: {resp.text[:300]}")
except Exception as e:
    print(f"  [FAIL] GROQ API: ERROR - {e}")

# ---- Test 2: Gemini API ----
print("\n[2/2] Testing GEMINI API...")
print(f"  Key: {GEMINI_API_KEY[:8]}...{GEMINI_API_KEY[-4:]}" if len(GEMINI_API_KEY) > 12 else "  Key: NOT SET")

try:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    resp = requests.post(
        url,
        json={
            'contents': [{'parts': [{'text': 'Say hello in one sentence as Wizzy, an e-commerce assistant.'}]}],
            'generationConfig': {'maxOutputTokens': 50, 'temperature': 0.7}
        },
        timeout=15
    )
    
    if resp.status_code == 200:
        data = resp.json()
        reply = data['candidates'][0]['content']['parts'][0]['text']
        print(f"  [OK] GEMINI API: WORKING")
        print(f"  Model: gemini-2.5-flash")
        print(f"  Response: {reply.strip()}")
    else:
        print(f"  [FAIL] GEMINI API: HTTP {resp.status_code}")
        error_data = resp.json()
        error_msg = error_data.get('error', {}).get('message', resp.text[:300])
        print(f"  Error: {error_msg}")
except Exception as e:
    print(f"  [FAIL] GEMINI API: ERROR - {e}")

print("\n" + "=" * 60)
print("  Test Complete")
print("=" * 60)
