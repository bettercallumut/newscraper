import pytest
from unittest.mock import MagicMock, patch
from chronos.analysis.gemini_analyzer import GeminiAnalyzer
import json

@pytest.fixture
def mock_gemini_model():
    """
    Fixture to mock the Gemini Pro model. It simulates the response from the API.
    """
    # The response from the API is an object with a 'text' attribute.
    mock_response = MagicMock()
    
    # This is the expected JSON output that the model should generate.
    # It is wrapped in a markdown block, as is common with some models.
    mock_response.text = """
    ```json
    {
      "source_url": "http://example.com/news/1",
      "source_type": "News",
      "headline": "Test Headline",
      "full_text": "This is the full text of the article.",
      "analysis": {
        "summary": "This is a three-sentence summary.",
        "news_value_score": 7,
        "category": "Politics",
        "keywords": ["test", "politics", "news", "article", "gemini"]
      },
      "instagram_package": {
        "caption": "A compelling caption. #Test",
        "hashtags": ["#testing", "#politics", "#news", "#breaking", "#turkey"],
        "image_generation_prompt": "A vivid image prompt."
      }
    }
    ```
    """
    
    mock_model = MagicMock()
    mock_model.generate_content.return_value = mock_response
    return mock_model

@patch('google.generativeai.GenerativeModel')
def test_analyze_text_success(mock_generative_model, mock_gemini_model):
    """
    Tests the successful analysis of text, ensuring the prompt is correct
    and the JSON response is parsed properly.
    """
    # Configure the mock to return our simulated model.
    mock_generative_model.return_value = mock_gemini_model
    
    analyzer = GeminiAnalyzer(api_key="fake-api-key")
    
    analysis_result = analyzer.analyze_text(
        full_text="This is the full text of the article.",
        source_url="http://example.com/news/1",
        source_type="News",
        headline="Test Headline"
    )
    
    # 1. Verify that the model's generate_content method was called.
    mock_gemini_model.generate_content.assert_called_once()
    
    # 2. Verify the prompt contains the key elements.
    prompt_arg = mock_gemini_model.generate_content.call_args[0][0]
    assert "# INTEL ANALYSIS DIRECTIVE" in prompt_arg
    assert "This is the full text of the article." in prompt_arg
    assert '"source_url": "http://example.com/news/1"' in prompt_arg
    
    # 3. Verify the parsed output is correct.
    assert analysis_result['analysis']['news_value_score'] == 7
    assert analysis_result['instagram_package']['hashtags'][0] == "#testing"
    assert "A compelling caption" in analysis_result['instagram_package']['caption']

@patch('google.generativeai.GenerativeModel')
def test_analyze_text_api_error(mock_generative_model):
    """
    Tests the error handling when the Gemini API call fails.
    """
    # Configure the mock to raise an exception.
    mock_model = MagicMock()
    mock_model.generate_content.side_effect = Exception("API Failure")
    mock_generative_model.return_value = mock_model
    
    analyzer = GeminiAnalyzer(api_key="fake-api-key")
    
    result = analyzer.analyze_text("Some text", "url", "type", "headline")
    
    assert "error" in result
    assert result['error'] == "API Failure"

@patch('google.generativeai.GenerativeModel')
def test_analyze_text_json_parsing_error(mock_generative_model):
    """
    Tests the error handling when the API returns invalid JSON.
    """
    # Configure the mock to return a malformed response.
    mock_response = MagicMock()
    mock_response.text = "This is not JSON."
    
    mock_model = MagicMock()
    mock_model.generate_content.return_value = mock_response
    mock_generative_model.return_value = mock_model
    
    analyzer = GeminiAnalyzer(api_key="fake-api-key")
    
    result = analyzer.analyze_text("Some text", "url", "type", "headline")
    
    assert "error" in result
    assert "Expecting value" in result['error'] # from json.JSONDecodeError
    assert result['raw_response'] == "This is not JSON."