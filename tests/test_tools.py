import pytest
from unittest.mock import patch, MagicMock
from app import gmail_send_email

def test_gmail_send_email_parsing():
    """Test if the tool correctly parses the input string using Regex."""
    test_input = "recipient=test@example.com, subject=Hello, body=This is a test"
    
    # Mock the subprocess.run to avoid actual CLI calls
    with patch('subprocess.run') as mock_run:
        mock_run.return_value = MagicMock(returncode=0, stdout="Success")
        
        result = gmail_send_email.invoke(test_input)
        assert "SUCCESS" in result
        
def test_gmail_send_email_missing_fields():
    """Test if the tool handles missing input fields gracefully."""
    test_input = "recipient=test@example.com" # Missing subject and body
    
    result = gmail_send_email.invoke(test_input)
    assert "ERROR" in result or "Σφάλμα" in result