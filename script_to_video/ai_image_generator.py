"""AI Image Generator - DALL-E 3 wrapper."""

import os
import httpx

try:
    import openai
except ImportError:
    openai = None


STYLE_MAP = {
    "realistic": "natural",
    "anime": "vivid",
    "3d": "vivid",
    "digital_art": "vivid",
    "photographic": "natural",
}

SIZE_MAP = {
    "9:16": "1024x1792",
    "16:9": "1792x1024",
    "1:1": "1024x1024",
}


class AIImageGenerator:
    def __init__(self, api_key: str = None, base_url: str = None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = base_url or "https://api.openai.com/v1"

    def generate_image(self, prompt: str, style: str, aspect_ratio: str) -> dict:
        """Generate an image using DALL-E 3. Returns {url, revised_prompt}."""
        if not self.api_key:
            raise ValueError("OpenAI API key not configured")
        if openai is None:
            raise RuntimeError("openai package not installed")

        dall_e_style = STYLE_MAP.get(style, "natural")
        size = SIZE_MAP.get(aspect_ratio, "1024x1024")

        client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size=size,
            style=dall_e_style,
            quality="standard",
            n=1,
        )

        image = response.data[0]
        return {
            "url": image.url,
            "revised_prompt": getattr(image, "revised_prompt", prompt),
        }

    def download_image(self, url: str, output_path: str) -> str:
        """Download an image from URL to local file. Returns output_path."""
        with httpx.Client(timeout=60) as client:
            resp = client.get(url)
            resp.raise_for_status()
            with open(output_path, "wb") as f:
                f.write(resp.content)
        return output_path
