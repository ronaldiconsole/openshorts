import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from script_to_video.stv_app import stv_app


client = TestClient(stv_app)


class TestCreateVideo:
    def test_returns_job_id(self):
        with patch("script_to_video.stv_app._get_api_keys", return_value={
            "openai_key": "test", "elevenlabs_key": "test",
            "unsplash_key": "test", "pexels_key": "test",
        }):
            response = client.post("/create", json={
                "title": "Test",
                "scenes": [{"text": "Hello", "image_source": "ai_generate", "image_prompt": "cat"}],
                "voice_provider": "elevenlabs",
                "voice_id": "v1",
            })
            assert response.status_code == 200
            data = response.json()
            assert "job_id" in data
            assert data["status"] == "queued"

    def test_missing_scenes_returns_422(self):
        response = client.post("/create", json={"title": "Test"})
        assert response.status_code == 422


class TestGetStatus:
    def test_not_found(self):
        response = client.get("/status/nonexistent")
        assert response.status_code == 404

    def test_returns_status(self):
        from script_to_video.stv_app import stv_jobs
        stv_jobs["test-123"] = {
            "status": "processing",
            "progress": 50,
            "current_step": "Scene 1/2",
            "logs": ["started"],
            "result": None,
            "created_at": 0,
            "output_dir": "/tmp/test",
        }
        response = client.get("/status/test-123")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "processing"
        assert data["progress"] == 50
        del stv_jobs["test-123"]


class TestStockSearch:
    def test_returns_images(self):
        with patch("script_to_video.stv_app._get_api_keys", return_value={
            "unsplash_key": "test", "pexels_key": "test",
            "unsplash_base_url": "https://api.unsplash.com", "pexels_base_url": "https://api.pexels.com",
        }):
            with patch("script_to_video.stock_image.StockImageSearch.search", return_value=[
                {"id": "1", "url": "https://img.com/1.jpg", "thumb": "https://img.com/1s.jpg", "author": "Test", "source": "unsplash"}
            ]):
                response = client.get("/stock-search?q=nature&provider=unsplash")
                assert response.status_code == 200
                data = response.json()
                assert "images" in data
                assert len(data["images"]) == 1


class TestVoices:
    def test_openai_voices(self):
        response = client.get("/voices?provider=openai")
        assert response.status_code == 200
        data = response.json()
        assert "voices" in data
        assert len(data["voices"]) > 0


class TestUploadImage:
    def test_upload_returns_file_id(self):
        import io
        files = {"file": ("test.jpg", io.BytesIO(b"fake_image"), "image/jpeg")}
        response = client.post("/upload-image", files=files)
        assert response.status_code == 200
        data = response.json()
        assert "file_id" in data
        assert "url" in data
