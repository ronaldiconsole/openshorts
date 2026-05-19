"""TTS Engine - ElevenLabs + OpenAI Text-to-Speech wrapper."""

import httpx
import os

try:
    import openai
except ImportError:
    openai = None


OPENAI_VOICES = [
    {"id": "alloy", "name": "Alloy", "provider": "openai"},
    {"id": "echo", "name": "Echo", "provider": "openai"},
    {"id": "fable", "name": "Fable", "provider": "openai"},
    {"id": "onyx", "name": "Onyx", "provider": "openai"},
    {"id": "nova", "name": "Nova", "provider": "openai"},
    {"id": "shimmer", "name": "Shimmer", "provider": "openai"},
]


class TTSEngine:
    def __init__(self, elevenlabs_key: str = None, openai_key: str = None, elevenlabs_base_url: str = None, openai_base_url: str = None):
        self.elevenlabs_key = elevenlabs_key or os.environ.get("ELEVENLABS_API_KEY")
        self.openai_key = openai_key or os.environ.get("OPENAI_API_KEY")
        self.elevenlabs_base_url = elevenlabs_base_url or "https://api.elevenlabs.io"
        self.openai_base_url = openai_base_url or "https://api.openai.com/v1"

    def generate_audio(self, text: str, voice_id: str, provider: str, output_path: str) -> str:
        """Generate audio from text. Returns output_path on success."""
        if provider == "elevenlabs":
            return self._generate_elevenlabs(text, voice_id, output_path)
        elif provider == "openai":
            return self._generate_openai(text, voice_id, output_path)
        else:
            raise ValueError(f"Unknown provider: {provider}")

    def list_voices(self, provider: str) -> list:
        """List available voices for a provider."""
        if provider == "elevenlabs":
            return self._list_elevenlabs_voices()
        elif provider == "openai":
            return self._list_openai_voices()
        else:
            raise ValueError(f"Unknown provider: {provider}")

    def _generate_elevenlabs(self, text: str, voice_id: str, output_path: str) -> str:
        if not self.elevenlabs_key:
            raise ValueError("ElevenLabs API key not configured")

        url = f"{self.elevenlabs_base_url}/v1/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": self.elevenlabs_key,
            "Content-Type": "application/json",
        }
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
        }

        with httpx.Client(timeout=60) as client:
            resp = client.post(url, json=payload, headers=headers)
            if resp.status_code != 200:
                raise RuntimeError(f"ElevenLabs API error: {resp.status_code} {resp.text[:200]}")
            with open(output_path, "wb") as f:
                f.write(resp.content)

        return output_path

    def _generate_openai(self, text: str, voice_id: str, output_path: str) -> str:
        if not self.openai_key:
            raise ValueError("OpenAI API key not configured")
        if openai is None:
            raise RuntimeError("openai package not installed")

        client = openai.OpenAI(api_key=self.openai_key, base_url=self.openai_base_url)
        response = client.audio.speech.create(
            model="tts-1",
            voice=voice_id,
            input=text,
        )
        with open(output_path, "wb") as f:
            f.write(response.read())

        return output_path

    def _list_elevenlabs_voices(self) -> list:
        if not self.elevenlabs_key:
            raise ValueError("ElevenLabs API key not configured")

        url = f"{self.elevenlabs_base_url}/v1/voices"
        headers = {"xi-api-key": self.elevenlabs_key}

        with httpx.Client(timeout=30) as client:
            resp = client.get(url, headers=headers)
            if resp.status_code != 200:
                raise RuntimeError(f"ElevenLabs API error: {resp.status_code}")
            data = resp.json()

        return [
            {"id": v["voice_id"], "name": v["name"], "provider": "elevenlabs"}
            for v in data.get("voices", [])
        ]

    def _list_openai_voices(self) -> list:
        return OPENAI_VOICES
