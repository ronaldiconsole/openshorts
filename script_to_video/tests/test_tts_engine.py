import pytest
import os
from unittest.mock import patch, MagicMock, mock_open
from script_to_video.tts_engine import TTSEngine


class TestTTSEngineInit:
    def test_init_with_elevenlabs_key(self):
        engine = TTSEngine(elevenlabs_key="test_key")
        assert engine.elevenlabs_key == "test_key"
        assert engine.openai_key is None

    def test_init_with_openai_key(self):
        engine = TTSEngine(openai_key="test_key")
        assert engine.openai_key == "test_key"
        assert engine.elevenlabs_key is None

    def test_init_with_both_keys(self):
        engine = TTSEngine(elevenlabs_key="el_key", openai_key="oa_key")
        assert engine.elevenlabs_key == "el_key"
        assert engine.openai_key == "oa_key"


class TestGenerateAudio:
    def test_generate_audio_elevenlabs_success(self, tmp_path):
        engine = TTSEngine(elevenlabs_key="test_key")
        output = str(tmp_path / "audio.mp3")

        with patch("httpx.Client") as mock_client_class:
            mock_client = MagicMock()
            mock_client_class.return_value.__enter__ = MagicMock(return_value=mock_client)
            mock_client_class.return_value.__exit__ = MagicMock(return_value=False)
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.content = b"fake_audio_data"
            mock_client.post.return_value = mock_response

            result = engine.generate_audio("Hello world", "voice_id", "elevenlabs", output)
            assert result == output

    def test_generate_audio_openai_success(self, tmp_path):
        engine = TTSEngine(openai_key="test_key")
        output = str(tmp_path / "audio.mp3")

        with patch("script_to_video.tts_engine.openai.OpenAI") as mock_cls:
            mock_client = MagicMock()
            mock_cls.return_value = mock_client
            mock_response = MagicMock()
            mock_response.read.return_value = b"fake_audio"
            mock_client.audio.speech.create.return_value = mock_response

            result = engine.generate_audio("Hello world", "alloy", "openai", output)
            assert result == output

    def test_generate_audio_invalid_provider(self, tmp_path):
        engine = TTSEngine()
        with pytest.raises(ValueError, match="Unknown provider"):
            engine.generate_audio("text", "voice", "invalid_provider", str(tmp_path / "a.mp3"))

    def test_generate_audio_elevenlabs_missing_key(self, tmp_path):
        engine = TTSEngine()
        with pytest.raises(ValueError, match="ElevenLabs API key not configured"):
            engine.generate_audio("text", "voice", "elevenlabs", str(tmp_path / "a.mp3"))

    def test_generate_audio_openai_missing_key(self, tmp_path):
        engine = TTSEngine()
        with pytest.raises(ValueError, match="OpenAI API key not configured"):
            engine.generate_audio("text", "voice", "openai", str(tmp_path / "a.mp3"))


class TestListVoices:
    def test_list_voices_elevenlabs(self):
        engine = TTSEngine(elevenlabs_key="test")
        with patch("httpx.Client") as mock_client_class:
            mock_client = MagicMock()
            mock_client_class.return_value.__enter__ = MagicMock(return_value=mock_client)
            mock_client_class.return_value.__exit__ = MagicMock(return_value=False)
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "voices": [
                    {"voice_id": "v1", "name": "Rachel"},
                    {"voice_id": "v2", "name": "Adam"},
                ]
            }
            mock_client.get.return_value = mock_response

            voices = engine.list_voices("elevenlabs")
            assert len(voices) == 2
            assert voices[0]["name"] == "Rachel"

    def test_list_voices_openai(self):
        engine = TTSEngine(openai_key="test")
        voices = engine.list_voices("openai")
        assert len(voices) > 0
        assert any(v["id"] == "alloy" for v in voices)

    def test_list_voices_invalid_provider(self):
        engine = TTSEngine()
        with pytest.raises(ValueError, match="Unknown provider"):
            engine.list_voices("invalid")
