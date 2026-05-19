"""Video Assembler - FFmpeg pipeline for image + audio + subtitle → video."""

import subprocess
import os
import math


ASPECT_SIZES = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
}

SUBTITLE_STYLES = {
    "default": "FontSize=24,PrimaryColour=&HFFFFFF&,OutlineColour=&H000000&,Outline=2,Alignment=2,MarginV=60",
    "bold": "FontSize=28,PrimaryColour=&HFFFFFF&,OutlineColour=&H000000&,Outline=3,Bold=1,Alignment=2,MarginV=60",
    "minimal": "FontSize=20,PrimaryColour=&HFFFFFF&,OutlineColour=&H000000&,Outline=1,Alignment=2,MarginV=40",
}


class VideoAssembler:
    def generate_srt(self, text: str, duration: float, output_path: str) -> str:
        """Generate SRT subtitle file from text. Returns output_path."""
        words = text.split()
        # Split into segments of ~8 words each
        segment_size = 8
        segments = []
        for i in range(0, len(words), segment_size):
            segments.append(" ".join(words[i : i + segment_size]))

        if not segments:
            segments = [text]

        time_per_segment = duration / len(segments)

        srt_lines = []
        for i, seg in enumerate(segments):
            start = i * time_per_segment
            end = (i + 1) * time_per_segment
            srt_lines.append(str(i + 1))
            srt_lines.append(f"{self._format_time(start)} --> {self._format_time(end)}")
            srt_lines.append(seg)
            srt_lines.append("")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(srt_lines))

        return output_path

    def assemble_scene(
        self,
        image_path: str,
        audio_path: str,
        subtitle_text: str,
        output_path: str,
        aspect_ratio: str,
        subtitle_style: str = "default",
    ) -> str:
        """Assemble a single scene: image + audio + subtitle → video. Returns output_path."""
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio not found: {audio_path}")

        width, height = ASPECT_SIZES.get(aspect_ratio, (1080, 1920))

        # Get audio duration
        duration = self._get_audio_duration(audio_path)

        # Generate subtitle file
        srt_path = output_path.replace(".mp4", ".srt")
        self.generate_srt(subtitle_text, duration, srt_path)

        # Build FFmpeg filter
        style = SUBTITLE_STYLES.get(subtitle_style, SUBTITLE_STYLES["default"])
        # Escape path for FFmpeg subtitle filter (colaps backslashes and colons)
        srt_escaped = srt_path.replace("\\", "/").replace(":", "\\:")
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,"
            f"subtitles='{srt_escaped}':force_style='{style}'"
        )

        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", image_path,
            "-i", audio_path,
            "-vf", vf,
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-c:a", "aac",
            "-b:a", "192k",
            "-t", str(duration),
            "-pix_fmt", "yuv420p",
            "-shortest",
            output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"FFmpeg error: {result.stderr[-500:]}")

        return output_path

    def concat_scenes(self, scene_paths: list, output_path: str) -> str:
        """Concatenate multiple scene videos into one. Returns output_path."""
        if not scene_paths:
            raise ValueError("No scenes to concatenate")

        # Create concat list file
        list_path = output_path + ".filelist.txt"
        with open(list_path, "w") as f:
            for path in scene_paths:
                f.write(f"file '{os.path.abspath(path)}'\n")

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_path,
            "-c", "copy",
            output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        os.remove(list_path)

        if result.returncode != 0:
            raise RuntimeError(f"FFmpeg concat error: {result.stderr[-500:]}")

        return output_path

    def _get_audio_duration(self, audio_path: str) -> float:
        """Get audio file duration in seconds."""
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffprobe error: {result.stderr}")
        return float(result.stdout.strip())

    def _format_time(self, seconds: float) -> str:
        """Format seconds to SRT time format (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
