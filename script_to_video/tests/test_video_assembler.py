import pytest
import os
import subprocess
from unittest.mock import patch, MagicMock
from script_to_video.video_assembler import VideoAssembler


class TestGenerateSrt:
    def test_creates_valid_srt(self, tmp_path):
        va = VideoAssembler()
        output = str(tmp_path / "test.srt")
        result = va.generate_srt("Hello world, this is a test.", 5.0, output)
        assert result == output
        assert os.path.exists(output)
        with open(output) as f:
            content = f.read()
        assert "1" in content
        assert "-->" in content
        assert "Hello world" in content

    def test_long_text_splits_into_segments(self, tmp_path):
        va = VideoAssembler()
        text = "This is a long sentence that should be split into multiple subtitle segments for better readability."
        output = str(tmp_path / "test.srt")
        va.generate_srt(text, 10.0, output)
        with open(output) as f:
            content = f.read()
        # Should have multiple subtitle entries
        assert content.count("-->") >= 2


class TestAssembleScene:
    def test_creates_mp4_vertical(self, tmp_path):
        va = VideoAssembler()
        # Create a dummy image
        img = str(tmp_path / "scene.jpg")
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=blue:s=1920x1080:d=1",
            "-frames:v", "1", img
        ], capture_output=True)
        # Create a dummy audio
        audio = str(tmp_path / "scene.mp3")
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
            "-t", "3", "-q:a", "9", audio
        ], capture_output=True)

        output = str(tmp_path / "scene.mp4")
        result = va.assemble_scene(
            image_path=img,
            audio_path=audio,
            subtitle_text="Test subtitle",
            output_path=output,
            aspect_ratio="9:16",
            subtitle_style="default",
        )
        assert result == output
        assert os.path.exists(output)
        assert os.path.getsize(output) > 0

    def test_creates_mp4_horizontal(self, tmp_path):
        va = VideoAssembler()
        img = str(tmp_path / "scene.jpg")
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=red:s=1920x1080:d=1",
            "-frames:v", "1", img
        ], capture_output=True)
        audio = str(tmp_path / "scene.mp3")
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
            "-t", "3", "-q:a", "9", audio
        ], capture_output=True)

        output = str(tmp_path / "scene.mp4")
        result = va.assemble_scene(
            image_path=img,
            audio_path=audio,
            subtitle_text="Test",
            output_path=output,
            aspect_ratio="16:9",
        )
        assert result == output

    def test_missing_image_raises(self, tmp_path):
        va = VideoAssembler()
        audio = str(tmp_path / "a.mp3")
        with open(audio, "wb") as f:
            f.write(b"\x00")
        with pytest.raises(FileNotFoundError):
            va.assemble_scene("/nonexistent.jpg", audio, "text", "/tmp/out.mp4", "9:16")


class TestConcatScenes:
    def test_joins_clips(self, tmp_path):
        va = VideoAssembler()
        # Create two tiny clips
        clips = []
        for i in range(2):
            clip = str(tmp_path / f"clip{i}.mp4")
            subprocess.run([
                "ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=blue:s=320x240:d=1",
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-t", "1", "-c:v", "libx264", "-c:a", "aac", "-pix_fmt", "yuv420p", clip
            ], capture_output=True)
            clips.append(clip)

        output = str(tmp_path / "final.mp4")
        result = va.concat_scenes(clips, output)
        assert result == output
        assert os.path.exists(output)
