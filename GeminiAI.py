from google import genai
from google.genai import types
from config import gemini_apikey
import google.generativeai as genai_old

def gemini_response(query):
    """Get response from Gemini AI - returns text only, no speaking"""
    try:
        # Use the old package with correct model name
        genai_old.configure(api_key=gemini_apikey)
        model = genai_old.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(query)
        answer = response.text
        
        print(f"\nGemini: {answer}\n")
        return answer
        
    except Exception as e:
        error_msg = "Sorry sir, I couldn't process that request"
        print(f"Gemini Error: {e}")
        return error_msg
