import pytest
import os
from unittest.mock import patch, MagicMock
from script_to_video.pipeline import ScriptToVideoPipeline
from script_to_video.models import VideoRequest, SceneRequest, ImageSource, AspectRatio


class TestProcessScene:
    def test_process_scene_ai_image(self, tmp_path):
        pipeline = ScriptToVideoPipeline(config={
            "openai_key": "test",
            "elevenlabs_key": "test",
        })
        scene = SceneRequest(
            text="Hello world",
            image_source=ImageSource.ai_generate,
            image_prompt="A sunset",
            duration=3,
        )
        scene_dir = str(tmp_path / "scene0")
        os.makedirs(scene_dir)

        # Mock all external calls
        with patch.object(pipeline.image_gen, "generate_image", return_value={"url": "https://img.com/1.png", "revised_prompt": "sunset"}) as mock_gen, \
             patch.object(pipeline.image_gen, "download_image", return_value=str(tmp_path / "scene0" / "img.png")) as mock_dl, \
             patch.object(pipeline.tts, "generate_audio", return_value=str(tmp_path / "scene0" / "audio.mp3")) as mock_tts, \
             patch.object(pipeline.assembler, "assemble_scene", return_value=str(tmp_path / "scene0" / "scene.mp4")) as mock_asm:

            result = pipeline._process_scene(scene, 0, scene_dir, "9:16", "default", "elevenlabs", "voice1")
            assert result.endswith("scene.mp4")
            mock_gen.assert_called_once()

    def test_process_scene_stock_image(self, tmp_path):
        pipeline = ScriptToVideoPipeline(config={
            "unsplash_key": "test",
            "elevenlabs_key": "test",
        })
        scene = SceneRequest(
            text="Nature is beautiful",
            image_source=ImageSource.stock,
            image_url="https://unsplash.com/img.jpg",
            duration=5,
        )
        scene_dir = str(tmp_path / "scene0")
        os.makedirs(scene_dir)

        with patch.object(pipeline.stock, "download_image", return_value=str(tmp_path / "scene0" / "img.jpg")) as mock_dl, \
             patch.object(pipeline.tts, "generate_audio", return_value=str(tmp_path / "scene0" / "audio.mp3")), \
             patch.object(pipeline.assembler, "assemble_scene", return_value=str(tmp_path / "scene0" / "scene.mp4")):

            result = pipeline._process_scene(scene, 0, scene_dir, "9:16", "default", "elevenlabs", "voice1")
            assert result.endswith("scene.mp4")
            mock_dl.assert_called_once_with("https://unsplash.com/img.jpg", str(tmp_path / "scene0" / "image.jpg"))


class TestProcessVideo:
    def test_single_scene(self, tmp_path):
        pipeline = ScriptToVideoPipeline(config={
            "openai_key": "test",
            "elevenlabs_key": "test",
        })
        request = VideoRequest(
            title="Test Video",
            scenes=[SceneRequest(text="Hello", image_source=ImageSource.ai_generate, image_prompt="A cat", duration=3)],
            voice_provider="elevenlabs",
            voice_id="voice1",
            aspect_ratio=AspectRatio.vertical,
        )

        with patch.object(pipeline, "_process_scene", return_value=str(tmp_path / "scene0.mp4")), \
             patch.object(pipeline.assembler, "concat_scenes", return_value=str(tmp_path / "output.mp4")):

            result = pipeline.process_video(request, str(tmp_path))
            assert result.endswith(".mp4")

    def test_multi_scene(self, tmp_path):
        pipeline = ScriptToVideoPipeline(config={
            "openai_key": "test",
            "elevenlabs_key": "test",
        })
        request = VideoRequest(
            title="Multi Scene",
            scenes=[
                SceneRequest(text="Scene 1", image_source=ImageSource.ai_generate, image_prompt="cat", duration=3),
                SceneRequest(text="Scene 2", image_source=ImageSource.ai_generate, image_prompt="dog", duration=3),
            ],
            voice_provider="elevenlabs",
            voice_id="voice1",
        )

        call_count = [0]
        def mock_process_scene(*args, **kwargs):
            call_count[0] += 1
            return str(tmp_path / f"scene{call_count[0]-1}.mp4")

        with patch.object(pipeline, "_process_scene", side_effect=mock_process_scene), \
             patch.object(pipeline.assembler, "concat_scenes", return_value=str(tmp_path / "output.mp4")) as mock_concat:

            result = pipeline.process_video(request, str(tmp_path))
            assert call_count[0] == 2
            mock_concat.assert_called_once()

    def test_progress_callback(self, tmp_path):
        pipeline = ScriptToVideoPipeline(config={"openai_key": "test", "elevenlabs_key": "test"})
        request = VideoRequest(
            title="Test",
            scenes=[SceneRequest(text="Hi", image_source=ImageSource.ai_generate, image_prompt="x", duration=2)],
        )

        progress_calls = []
        def on_progress(current, total, step):
            progress_calls.append((current, total, step))

        with patch.object(pipeline, "_process_scene", return_value=str(tmp_path / "s0.mp4")), \
             patch.object(pipeline.assembler, "concat_scenes", return_value=str(tmp_path / "out.mp4")):

            pipeline.process_video(request, str(tmp_path), progress_callback=on_progress)
            assert len(progress_calls) > 0
