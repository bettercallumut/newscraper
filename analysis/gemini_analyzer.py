import google.generativeai as genai
import json

class GeminiAnalyzer:
    """
    A class to handle the analysis of text content using the Google Gemini Pro API.
    """

    def __init__(self, api_key):
        """
        Initializes the analyzer and configures the Gemini API key.
        """
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')

    def analyze_text(self, full_text: str, source_url: str, source_type: str, headline: str) -> dict:
        """
        Analyzes the given text using Gemini Pro and returns a structured JSON response.

        Args:
            full_text: The full text of the news article or social media post.
            source_url: The original URL of the content.
            source_type: The type of the source ('News', 'X', 'Reddit').
            headline: The original headline of the content.

        Returns:
            A dictionary containing the analysis results, or an error dictionary.
        """
        prompt = self._build_prompt(full_text, source_url, source_type, headline)
        
        try:
            response = self.model.generate_content(prompt)
            cleaned_response = response.text.strip().replace('```json', '').replace('```', '').strip()
            analysis_result = json.loads(cleaned_response)
            return analysis_result
        except Exception as e:
            print(f"Error during Gemini API call or JSON parsing: {e}")
            return {"error": str(e), "raw_response": response.text if 'response' in locals() else "No response"}

    def _build_prompt(self, full_text: str, source_url: str, source_type: str, headline: str) -> str:
        """
        Constructs the detailed prompt for the Gemini API call.
        """
        # Sanitize the full_text to avoid breaking the JSON structure in the prompt
        sanitized_full_text = json.dumps(full_text)

        return f"""
# INTEL ANALYSIS DIRECTIVE
# ANALYST: GEMINI PRO
# RESPONSE FORMAT: JSON ONLY

# TASK:
Analyze the following raw text content. Your function is to act as a senior news editor. First, determine the content's "News Value Score" on a scale of 1 to 10, based on urgency, public impact, and emotional weight (e.g., major crime, national policy changes, significant accidents are high; celebrity gossip or minor events are low). Second, prepare a standardized intelligence package for a downstream AI social media operative. The output must strictly adhere to the requested JSON schema. No additional commentary.

# RAW INTEL:
{sanitized_full_text}

# REQUIRED JSON OUTPUT SCHEMA:
{{
  "source_url": "{source_url}",
  "source_type": "{source_type}",
  "headline": "{headline}",
  "full_text": {sanitized_full_text},
  "analysis": {{
    "summary": "A concise, neutral, three-sentence summary of the event. Stick to the facts: who, what, when, where, why.",
    "news_value_score": "[An integer from 1 to 10]",
    "category": "['Crime', 'Politics', 'Economy', 'Accident', 'Social', 'Other']",
    "keywords": ["A list of 5 key terms relevant to the content"]
  }},
  "instagram_package": {{
    "caption": "A compelling, emotionally resonant, and engaging caption for an Instagram post, under 200 characters. Use appropriate emojis to enhance tone.",
    "hashtags": ["A list of 5 relevant and trending Turkish hashtags"],
    "image_generation_prompt": "A detailed, vivid prompt for an AI image generator (like Imagen or Midjourney) to create a powerful, symbolic, and photorealistic image that captures the essence of this news story. Do not describe a person's face. Focus on concepts, objects, and atmosphere."
  }}
}}
"""

if __name__ == '__main__':
    print("Gemini Analyzer module loaded. Ready for integration.")