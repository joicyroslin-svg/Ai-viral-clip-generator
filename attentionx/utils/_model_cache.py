# Whisper model cache - CPU ONLY for Windows policy fix
import torch

# Force CPU device globally
torch.set_default_device("cpu")

_model = None

def get_whisper_model():
    global _model
    if _model is None:
        try:
            import whisper
            _model = whisper.load_model("base", device="cpu")
        except:
            try:
                _model = whisper.load_model("tiny", device="cpu")
            except Exception as e:
                print(f"Model load failed: {e}")
                _model = None
    return _model
