"""Script-to-Video Pipeline - Orchestrates all modules."""

import os
import uuid
from typing import Callable, Optional

from .models import VideoRequest, SceneRequest, ImageSource
from .tts_engine import TTSEngine
from .ai_image_generator import AIImageGenerator
from .stock_image import StockImageSearch
from .video_assembler import VideoAssembler


class ScriptToVideoPipeline:
    def __init__(self, config: dict):
        """Initialize pipeline with API keys in config dict."""
        self.tts = TTSEngine(
            elevenlabs_key=config.get("elevenlabs_key"),
            openai_key=config.get("openai_key"),
        )
        self.image_gen = AIImageGenerator(api_key=config.get("openai_key"))
        self.stock = StockImageSearch(
            unsplash_key=config.get("unsplash_key"),
            pexels_key=config.get("pexels_key"),
        )
        self.assembler = VideoAssembler()

    def process_video(
        self,
        request: VideoRequest,
        output_dir: str,
        progress_callback: Optional[Callable] = None,
    ) -> str:
        """Process a full video request. Returns path to final video."""
        os.makedirs(output_dir, exist_ok=True)
        total = len(request.scenes)
        scene_paths = []

        for i, scene in enumerate(request.scenes):
            if progress_callback:
                progress_callback(i + 1, total, f"Processing scene {i + 1}/{total}")

            scene_dir = os.path.join(output_dir, f"scene{i}")
            os.makedirs(scene_dir, exist_ok=True)

            try:
                scene_path = self._process_scene(
                    scene=scene,
                    index=i,
                    scene_dir=scene_dir,
                    aspect_ratio=request.aspect_ratio.value,
                    subtitle_style=request.subtitle_style,
                    voice_provider=request.voice_provider,
                    voice_id=request.voice_id,
                )
                scene_paths.append(scene_path)
            except Exception as e:
                if progress_callback:
                    progress_callback(i + 1, total, f"Scene {i + 1} failed: {str(e)}")
                # Continue with remaining scenes
                continue

        if not scene_paths:
            raise RuntimeError("All scenes failed to process")

        if progress_callback:
            progress_callback(total, total, "Concatenating scenes...")

        # Concatenate all scenes
        final_path = os.path.join(output_dir, "output.mp4")
        if len(scene_paths) == 1:
            # Single scene: just use the path directly
            final_path = scene_paths[0]
        else:
            self.assembler.concat_scenes(scene_paths, final_path)

        if progress_callback:
            progress_callback(total, total, "Complete!")

        return final_path

    def _process_scene(
        self,
        scene: SceneRequest,
        index: int,
        scene_dir: str,
        aspect_ratio: str,
        subtitle_style: str,
        voice_provider: str,
        voice_id: str,
    ) -> str:
        """Process a single scene. Returns path to scene video."""
        # Step 1: Get image
        image_path = self._get_image(scene, scene_dir)

        # Step 2: Generate audio
        audio_path = os.path.join(scene_dir, "audio.mp3")
        self.tts.generate_audio(scene.text, voice_id, voice_provider, audio_path)

        # Step 3: Assemble scene
        output_path = os.path.join(scene_dir, "scene.mp4")
        self.assembler.assemble_scene(
            image_path=image_path,
            audio_path=audio_path,
            subtitle_text=scene.text,
            output_path=output_path,
            aspect_ratio=aspect_ratio,
            subtitle_style=subtitle_style,
        )

        return output_path

    def _get_image(self, scene: SceneRequest, scene_dir: str) -> str:
        """Get image based on scene's image_source. Returns local image path."""
        if scene.image_source == ImageSource.ai_generate:
            if not scene.image_prompt:
                raise ValueError("image_prompt required for ai_generate")
            result = self.image_gen.generate_image(
                prompt=scene.image_prompt,
                style=scene.image_style,
                aspect_ratio="9:16",  # Will be passed from scene
            )
            image_path = os.path.join(scene_dir, "image.png")
            self.image_gen.download_image(result["url"], image_path)
            return image_path

        elif scene.image_source == ImageSource.stock:
            if not scene.image_url:
                raise ValueError("image_url required for stock")
            image_path = os.path.join(scene_dir, "image.jpg")
            self.stock.download_image(scene.image_url, image_path)
            return image_path

        elif scene.image_source == ImageSource.upload:
            if not scene.image_file_id:
                raise ValueError("image_file_id required for upload")
            # Image should already be saved by the upload endpoint
            # Look for it in the uploads directory
            upload_dir = os.path.join(os.path.dirname(scene_dir), "uploads")
            # Find file matching the file_id
            for f in os.listdir(upload_dir) if os.path.exists(upload_dir) else []:
                if f.startswith(scene.image_file_id):
                    return os.path.join(upload_dir, f)
            raise FileNotFoundError(f"Uploaded image not found: {scene.image_file_id}")

        else:
            raise ValueError(f"Unknown image_source: {scene.image_source}")
