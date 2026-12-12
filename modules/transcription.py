
import os
import whisper
import numpy as np
import torch


_model = None


def load_whisper_model(model_name="base"):
    global _model

    if _model is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        _model = whisper.load_model(model_name, device=device)

    return _model


def transcribe_audio(audio_path, progress_callback=None, model_name="base"):

    try:
        if not audio_path:
            raise ValueError("No audio file was provided.")

        if not os.path.isfile(audio_path):
            raise FileNotFoundError(
                f"Audio file not found: {audio_path}"
            )

        if os.path.getsize(audio_path) == 0:
            raise ValueError("The audio file is empty.")

        if progress_callback:
            progress_callback(0.10, "Validating audio file...")

        audio = whisper.load_audio(audio_path)

        if audio is None or audio.size == 0:
            raise ValueError(
                "No audio frames detected. The audio file may be corrupted."
            )

        if not np.isfinite(audio).all():
            raise ValueError("The audio contains invalid audio values.")

        duration = len(audio) / whisper.audio.SAMPLE_RATE

        if duration < 1:
            raise ValueError(
                "Audio is too short. Please upload at least 1 second of audio."
            )

        if progress_callback:
            progress_callback(0.25, "Loading Whisper model...")

        model = load_whisper_model(model_name)

        if progress_callback:
            progress_callback(0.45, "Transcribing audio...")

        result = model.transcribe(
            audio,
            fp16=torch.cuda.is_available(),
            verbose=False
        )

        transcript = result.get("text", "").strip()

        if not transcript:
            raise ValueError(
                "No speech was detected in the audio. Please try another recording."
            )

        if progress_callback:
            progress_callback(1.0, "Transcription completed!")

        return transcript

    except FileNotFoundError:
        raise

    except ValueError:
        raise

    except Exception as e:
        raise RuntimeError(
            f"Audio transcription failed: {str(e)}"
        ) from e
