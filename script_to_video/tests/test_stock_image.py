import pytest
from unittest.mock import patch, MagicMock
from script_to_video.stock_image import StockImageSearch


class TestStockImageSearchInit:
    def test_init_with_keys(self):
        s = StockImageSearch(unsplash_key="u_key", pexels_key="p_key")
        assert s.unsplash_key == "u_key"
        assert s.pexels_key == "p_key"


class TestSearchUnsplash:
    def test_returns_list(self):
        s = StockImageSearch(unsplash_key="test")
        with patch("httpx.Client") as mock_cls:
            mock_client = MagicMock()
            mock_cls.return_value.__enter__ = MagicMock(return_value=mock_client)
            mock_cls.return_value.__exit__ = MagicMock(return_value=False)
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "results": [
                    {
                        "id": "p1",
                        "urls": {"regular": "https://img.com/1.jpg", "small": "https://img.com/1s.jpg"},
                        "user": {"name": "Photographer"},
                    }
                ]
            }
            mock_client.get.return_value = mock_response
            images = s.search("nature", "unsplash", limit=1)
            assert len(images) == 1
            assert images[0]["source"] == "unsplash"
            assert images[0]["author"] == "Photographer"

    def test_missing_key_raises(self):
        s = StockImageSearch()
        with pytest.raises(ValueError, match="Unsplash"):
            s.search("nature", "unsplash")


class TestSearchPexels:
    def test_returns_list(self):
        s = StockImageSearch(pexels_key="test")
        with patch("httpx.Client") as mock_cls:
            mock_client = MagicMock()
            mock_cls.return_value.__enter__ = MagicMock(return_value=mock_client)
            mock_cls.return_value.__exit__ = MagicMock(return_value=False)
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "photos": [
                    {
                        "id": 101,
                        "src": {"large": "https://pexels.com/1.jpg", "medium": "https://pexels.com/1m.jpg"},
                        "photographer": "Jane Doe",
                    }
                ]
            }
            mock_client.get.return_value = mock_response
            images = s.search("city", "pexels", limit=1)
            assert len(images) == 1
            assert images[0]["source"] == "pexels"

    def test_missing_key_raises(self):
        s = StockImageSearch()
        with pytest.raises(ValueError, match="Pexels"):
            s.search("city", "pexels")


class TestSearchInvalidProvider:
    def test_raises(self):
        s = StockImageSearch()
        with pytest.raises(ValueError, match="Unknown provider"):
            s.search("test", "invalid")


class TestSearchEmptyQuery:
    def test_returns_empty(self):
        s = StockImageSearch(unsplash_key="test")
        result = s.search("", "unsplash")
        assert result == []


class TestDownloadImage:
    def test_saves_file(self, tmp_path):
        s = StockImageSearch()
        output = str(tmp_path / "img.jpg")
        with patch("httpx.Client") as mock_cls:
            mock_client = MagicMock()
            mock_cls.return_value.__enter__ = MagicMock(return_value=mock_client)
            mock_cls.return_value.__exit__ = MagicMock(return_value=False)
            mock_response = MagicMock()
            mock_response.content = b"image_bytes"
            mock_client.get.return_value = mock_response
            result = s.download_image("https://img.com/1.jpg", output)
            assert result == output
