"""Hàm dùng chung cho lab (chép từ Chương 1, dùng lại ở Chương 3)."""
import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"   # ~0.5B tham số, ~1 GB ở BF16, vừa GPU 6GB
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DTYPE = torch.bfloat16 if DEVICE == "cuda" else torch.float32


def load(model_id: str = MODEL_ID):
    tok = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=DTYPE).to(DEVICE).eval()
    return tok, model


def sync():
    """GPU chạy bất đồng bộ: phải chờ GPU xong việc thì đo thời gian mới đúng."""
    if DEVICE == "cuda":
        torch.cuda.synchronize()


class Timer:
    def __enter__(self):
        sync()
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        sync()
        self.ms = (time.perf_counter() - self.t0) * 1000


def get_cache(out):
    """Transformers >= 5.x trả cache ở out.cache (bản cũ: out.past_key_values)."""
    return out.cache if "cache" in out else out.past_key_values


def kv_layer0(cache):
    """Lấy tensor K, V của layer 0 — API cache thay đổi giữa các bản transformers."""
    if hasattr(cache, "layers"):              # transformers >= 4.56
        return cache.layers[0].keys, cache.layers[0].values
    if hasattr(cache, "key_cache"):           # bản cũ hơn (DynamicCache)
        return cache.key_cache[0], cache.value_cache[0]
    return cache[0][0], cache[0][1]           # tuple kiểu rất cũ


def kv_bytes_per_token(cfg, bytes_per_elem: int = 2) -> int:
    """2 (K và V) x số layer x số KV head x head_dim x số byte mỗi phần tử."""
    head_dim = getattr(cfg, "head_dim", None) or cfg.hidden_size // cfg.num_attention_heads
    return 2 * cfg.num_hidden_layers * cfg.num_key_value_heads * head_dim * bytes_per_elem
