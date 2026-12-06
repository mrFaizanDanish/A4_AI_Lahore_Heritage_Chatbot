import os

import numpy as np
from dotenv import load_dotenv

MODEL_REPO = "sentence-transformers/all-MiniLM-L6-v2"
MAX_TOKENS = 256


class OnnxEmbedder:
    def __init__(self):
        import onnxruntime
        from huggingface_hub import hf_hub_download
        from tokenizers import Tokenizer

        self.tokenizer = Tokenizer.from_file(hf_hub_download(MODEL_REPO, "tokenizer.json"))
        self.tokenizer.enable_truncation(MAX_TOKENS)
        self.session = onnxruntime.InferenceSession(
            hf_hub_download(MODEL_REPO, "onnx/model.onnx"), providers=["CPUExecutionProvider"])
        self.input_names = {item.name for item in self.session.get_inputs()}

    def encode(self, text):
        encoding = self.tokenizer.encode(text)
        input_ids = np.array([encoding.ids], dtype=np.int64)
        attention_mask = np.array([encoding.attention_mask], dtype=np.int64)
        feeds = {"input_ids": input_ids, "attention_mask": attention_mask}
        if "token_type_ids" in self.input_names:
            feeds["token_type_ids"] = np.zeros_like(input_ids)
        token_vectors = self.session.run(None, feeds)[0]
        mask = attention_mask[..., None].astype(np.float32)
        vector = (token_vectors * mask).sum(axis=1) / mask.sum(axis=1)
        return (vector / np.linalg.norm(vector, axis=1, keepdims=True))[0]


def load_embedder():
    load_dotenv()
    if os.getenv("EMBEDDING_BACKEND", "").lower() == "onnx":
        return OnnxEmbedder()
    try:
        from ingest import load_model
        return load_model()
    except ImportError:
        return OnnxEmbedder()
