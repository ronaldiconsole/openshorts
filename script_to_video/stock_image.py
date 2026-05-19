"""Stock Image Search - Unsplash + Pexels API wrapper."""

import os
import httpx


class StockImageSearch:
    def __init__(self, unsplash_key: str = None, pexels_key: str = None, unsplash_base_url: str = None, pexels_base_url: str = None):
        self.unsplash_key = unsplash_key or os.environ.get("UNSPLASH_ACCESS_KEY")
        self.pexels_key = pexels_key or os.environ.get("PEXELS_API_KEY")
        self.unsplash_base_url = unsplash_base_url or "https://api.unsplash.com"
        self.pexels_base_url = pexels_base_url or "https://api.pexels.com"

    def search(self, query: str, provider: str = "unsplash", limit: int = 10) -> list:
        """Search for stock images. Returns list of {id, url, thumb, author, source}."""
        if not query or not query.strip():
            return []

        if provider == "unsplash":
            return self._search_unsplash(query, limit)
        elif provider == "pexels":
            return self._search_pexels(query, limit)
        else:
            raise ValueError(f"Unknown provider: {provider}")

    def download_image(self, url: str, output_path: str) -> str:
        """Download an image from URL. Returns output_path."""
        with httpx.Client(timeout=60) as client:
            resp = client.get(url)
            resp.raise_for_status()
            with open(output_path, "wb") as f:
                f.write(resp.content)
        return output_path

    def _search_unsplash(self, query: str, limit: int) -> list:
        if not self.unsplash_key:
            raise ValueError("Unsplash API key not configured")

        url = f"{self.unsplash_base_url}/search/photos"
        params = {"query": query, "per_page": limit}
        headers = {"Authorization": f"Client-ID {self.unsplash_key}"}

        with httpx.Client(timeout=30) as client:
            resp = client.get(url, params=params, headers=headers)
            if resp.status_code != 200:
                raise RuntimeError(f"Unsplash API error: {resp.status_code}")
            data = resp.json()

        return [
            {
                "id": photo["id"],
                "url": photo["urls"]["regular"],
                "thumb": photo["urls"]["small"],
                "author": photo["user"]["name"],
                "source": "unsplash",
            }
            for photo in data.get("results", [])
        ]

    def _search_pexels(self, query: str, limit: int) -> list:
        if not self.pexels_key:
            raise ValueError("Pexels API key not configured")

        url = f"{self.pexels_base_url}/v1/search"
        params = {"query": query, "per_page": limit}
        headers = {"Authorization": self.pexels_key}

        with httpx.Client(timeout=30) as client:
            resp = client.get(url, params=params, headers=headers)
            if resp.status_code != 200:
                raise RuntimeError(f"Pexels API error: {resp.status_code}")
            data = resp.json()

        return [
            {
                "id": str(photo["id"]),
                "url": photo["src"]["large"],
                "thumb": photo["src"]["medium"],
                "author": photo["photographer"],
                "source": "pexels",
            }
            for photo in data.get("photos", [])
        ]
