import whisper

class Whisper:
    def __init__(self, model_size="small"):
        self.model = whisper.load_model(model_size)

    def transcribe(self, audio_path: str) -> dict:
        result = self.model.transcribe(
            audio_path,
            language="pt",
            fp16=False,
        )

        return {
            "text": result["text"],
            "segments": result["segments"],
        }
