import sys
import os
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────
AUDIO_DIR = Path(__file__).parent.parent.parent / "audio_detection_v2"
sys.path.insert(0, str(AUDIO_DIR))

import torch
from PIL import Image
import numpy as np
from tensorflow import keras

from app.ml.image_model import predict_image
from app.ml.video_model import predict_video

# ── Chargement modèle audio (nouveau) ─────────────────────────────────────────
print("Loading image model...")
from app.ml.image_model import load_image_model
load_image_model()
print("Image model loaded")

print("Loading video model...")
from app.ml.video_model import load_video_model, load_feature_extractor
load_video_model()
load_feature_extractor()
print("Video model loaded")

print("Loading audio model...")
from audio_engine_claude_code import load_audio_engine, run_audio_inference
load_audio_engine()
print("Audio model loaded")


# ── Audio seul ────────────────────────────────────────────────────────────────
def run_audio_model(file_path: str) -> dict:
    try:
        with open(file_path, "rb") as f:
            audio_bytes = f.read()
        filename = Path(file_path).name
        result = run_audio_inference(audio_bytes, filename, max_segments=5)

        predicted = result.get("predicted_label", "real").lower()
        label = "FAKE" if predicted == "fake" else "REAL"
        if predicted == "suspect":
            label = "FAKE"  # suspect = traiter comme FAKE par sécurité

        return {
            "success": True,
            "result": {
                "label": label,
                "prob_fake": result.get("mean_score", 0.5),
                "prob_real": 1 - result.get("mean_score", 0.5),
                "score": result.get("mean_score", 0.5),
                "confidence": result.get("reliability_percent", 0),
                "decision": result.get("decision", "—"),
                "compliance_status": result.get("compliance_status", "—"),
                "fake_votes": result.get("fake_votes", 0),
                "real_votes": result.get("real_votes", 0),
                "model_name": "attack_agnostic_lcnn_logmel",
                "threshold": result.get("calibrated_threshold", 0.5),
            },
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ── Vidéo + Audio combinés ────────────────────────────────────────────────────
def run_video_with_audio(file_path: str) -> dict:
    try:
        import tempfile
        import subprocess

        video_result = predict_video(file_path)
        video_label = video_result.get("label", "REAL")

        audio_label = None
        audio_result = None
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_audio_path = tmp.name

        try:
            ret = subprocess.run(
                ["ffmpeg", "-y", "-i", file_path,
                 "-vn", "-acodec", "pcm_s16le",
                 "-ar", "16000", "-ac", "1",
                 tmp_audio_path],
                capture_output=True, timeout=60
            )
            if ret.returncode == 0 and Path(tmp_audio_path).stat().st_size > 0:
                audio_result = run_audio_model(tmp_audio_path)
                if audio_result.get("success"):
                    audio_label = audio_result["result"]["label"]
        except Exception:
            audio_result = None
        finally:
            if Path(tmp_audio_path).exists():
                os.remove(tmp_audio_path)

        final_label = "FAKE" if video_label == "FAKE" or audio_label == "FAKE" else "REAL"

        return {
            "success": True,
            "result": {
                "label": final_label,
                "model_name": "deepfake_video_model.h5 + attack_agnostic_lcnn_logmel",
                "video_analysis": video_result,
                "audio_analysis": audio_result.get("result") if audio_result and audio_result.get("success") else None,
                "decision_rule": "FAKE si vidéo OU audio détecte FAKE",
            },
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ── Point d'entrée ────────────────────────────────────────────────────────────
def run_model(media_type: str, file_path: str) -> dict:
    if media_type == "IMAGE":
        try:
            result = predict_image(file_path)
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
    elif media_type == "VIDEO":
        return run_video_with_audio(file_path)
    elif media_type == "AUDIO":
        return run_audio_model(file_path)
    else:
        return {"success": False, "error": f"Type non supporté: {media_type}"}
