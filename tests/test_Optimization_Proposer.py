import pytest
from unittest.mock import patch, MagicMock, PropertyMock
import Optimization_Proposer
import requests

# Sample fixtures for Dockerfile content and analysis data

@pytest.fixture
def sample_dockerfile():
    return """
FROM python:3.9-slim
COPY . /app
RUN pip install -r requirements.txt
CMD ["python", "app.py"]
"""

@pytest.fixture
def large_layer_dockerfile():
    return """
FROM ubuntu:22.04
RUN apt-get update
RUN apt-get install -y vim
RUN apt-get install -y curl
RUN apt-get install -y git
"""

@pytest.fixture
def empty_dockerfile():
    return ""

@pytest.fixture
def mock_layer_analysis():
    return {
        "base_image": "ubuntu:22.04",
        "total_layers": 4,
        "total_size": 2500,
        "cacheable_steps": 2,
        "recommendations": ["merge", "reorder"]
    }

@pytest.fixture
def mock_api_response():
    return MagicMock(status_code=200, json=MagicMock(return_value={"size": 150, "arch": "amd64"}))

# Test Class for analyze_dockerfile
class TestAnalyzeDockerfile:

    @patch('builtins.open', new_callable=MagicMock)
    def test_analyze_valid_dockerfile(self, mock_file, sample_dockerfile):
        """Test parsing of a valid Dockerfile string."""
        mock_file.return_value.__enter__.return_value.read.return_value = sample_dockerfile
        with patch('Optimization_Proposer.open', mock_file):
            result = Optimization_Proposer.analyze_dockerfile(sample_dockerfile)
        
        assert "base_image" in result
        assert result["total_layers"] > 0
        assert result["valid"] is True

    def test_analyze_empty_dockerfile(self, empty_dockerfile):
        """Test handling of an empty Dockerfile input."""
        result = Optimization_Proposer.analyze_dockerfile(empty_dockerfile)
        assert result["total_layers"] == 0
        assert result["valid"] is True
        assert len(result.get("steps", [])) == 0

    @patch('Optimization_Proposer.requests')
    def test_analyze_with_external_image_check_fail(self, mock_requests, sample_dockerfile):
        """Test analysis when external image verification fails."""
        mock_requests.get.return_value.raise_for_status.side_effect = Exception("Network Error")
        
        with patch('Optimization_Proposer.requests', mock_requests):
            result = Optimization_Proposer.analyze_dockerfile(sample_dockerfile)
        
        assert "base_image" in result
        # Expect fallback or empty verification status depending on implementation
        assert "verification_status" in result or "error" in result

# Test Class for get_base_image_info (External API)
class TestGetBaseImageInfo:

    @patch('Optimization_Proposer.requests.get')
    def test_fetch_info_success(self, mock_get, mock_api_response):
        """Test successful retrieval of base image metadata."""
        mock_get.return_value = mock_api_response
        
        result = Optimization_Proposer.get_base_image_info("ubuntu:22.04")
        
        assert result["size"] == 150
        assert result["arch"] == "amd64"
        mock_get.assert_called_once()

    @patch('Optimization_Proposer.requests.get')
    def test_fetch_info_network_error(self, mock_get):
        """Test error handling for network timeouts or connection errors."""
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection Failed")
        
        result = Optimization_Proposer.get_base_image_info("nonexistent:latest")
        
        assert result["size"] == 0
        assert "error" in result
        assert result["size"] != 150

    @patch('Optimization_Proposer.requests.get')
    def test_fetch_info_unauthorized(self, mock_get):
        """Test handling of 401 Unauthorized responses."""
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.json.side_effect = Exception("No JSON")
        mock_get.return_value = mock_response
        
        result = Optimization_Proposer.get_base_image