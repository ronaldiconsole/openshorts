import pytest
from unittest.mock import patch, MagicMock
from script_to_video.ai_image_generator import AIImageGenerator


class TestAIImageGeneratorInit:
    def test_init_with_key(self):
        gen = AIImageGenerator(api_key="test_key")
        assert gen.api_key == "test_key"

    def test_init_without_key_uses_env(self):
        with patch.dict("os.environ", {"OPENAI_API_KEY": "env_key"}):
            gen = AIImageGenerator()
            assert gen.api_key == "env_key"


class TestGenerateImage:
    def test_generate_vertical(self):
        gen = AIImageGenerator(api_key="test")
        with patch("script_to_video.ai_image_generator.openai.OpenAI") as mock_cls:
            mock_client = MagicMock()
            mock_cls.return_value = mock_client
            mock_client.images.generate.return_value = MagicMock(
                data=[MagicMock(url="https://example.com/img.png", revised_prompt="A city")]
            )
            result = gen.generate_image("A city", "realistic", "9:16")
            assert result["url"] == "https://example.com/img.png"
            assert result["revised_prompt"] == "A city"
            call_args = mock_client.images.generate.call_args
            assert call_args.kwargs["size"] == "1024x1792"

    def test_generate_horizontal(self):
        gen = AIImageGenerator(api_key="test")
        with patch("script_to_video.ai_image_generator.openai.OpenAI") as mock_cls:
            mock_client = MagicMock()
            mock_cls.return_value = mock_client
            mock_client.images.generate.return_value = MagicMock(
                data=[MagicMock(url="https://example.com/img.png", revised_prompt=None)]
            )
            result = gen.generate_image("A mountain", "realistic", "16:9")
            call_args = mock_client.images.generate.call_args
            assert call_args.kwargs["size"] == "1792x1024"

    def test_generate_with_styles(self):
        gen = AIImageGenerator(api_key="test")
        with patch("script_to_video.ai_image_generator.openai.OpenAI") as mock_cls:
            mock_client = MagicMock()
            mock_cls.return_value = mock_client
            mock_client.images.generate.return_value = MagicMock(
                data=[MagicMock(url="https://x.com/i.png", revised_prompt=None)]
            )
            # Test anime style
            gen.generate_image("A cat", "anime", "9:16")
            call_args = mock_client.images.generate.call_args
            assert call_args.kwargs["style"] == "vivid"

    def test_generate_missing_key(self):
        gen = AIImageGenerator(api_key=None)
        with patch.dict("os.environ", {"OPENAI_API_KEY": ""}, clear=False):
            gen.api_key = None
            with pytest.raises(ValueError, match="OpenAI API key"):
                gen.generate_image("prompt", "realistic", "9:16")


class TestDownloadImage:
    def test_download_saves_file(self, tmp_path):
        gen = AIImageGenerator(api_key="test")
        output = str(tmp_path / "img.png")
        with patch("httpx.Client") as mock_cls:
            mock_client = MagicMock()
            mock_cls.return_value.__enter__ = MagicMock(return_value=mock_client)
            mock_cls.return_value.__exit__ = MagicMock(return_value=False)
            mock_response = MagicMock()
            mock_response.content = b"fake_image_data"
            mock_client.get.return_value = mock_response
            result = gen.download_image("https://example.com/img.png", output)
            assert result == output

    def test_download_with_invalid_url(self, tmp_path):
        gen = AIImageGenerator(api_key="test")
        with patch("httpx.Client") as mock_cls:
            mock_client = MagicMock()
            mock_cls.return_value.__enter__ = MagicMock(return_value=mock_client)
            mock_cls.return_value.__exit__ = MagicMock(return_value=False)
            mock_response = MagicMock()
            mock_response.status_code = 404
            mock_response.raise_for_status.side_effect = Exception("404")
            mock_client.get.return_value = mock_response
            with pytest.raises(Exception):
                gen.download_image("https://bad.url", str(tmp_path / "img.png"))
