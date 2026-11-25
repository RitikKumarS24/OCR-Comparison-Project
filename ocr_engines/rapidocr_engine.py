import os
import time
import psutil
import cv2
from rapidocr import RapidOCR


class RapidOCREngine:
    """Wrapper for RapidOCR (v3.10.0, 2026) — Ultra-fast ONNX Runtime DBNet + SVTR pipeline."""

    def __init__(self):
        self.name = "RapidOCR"
        # Initialize RapidOCR v3 ONNX engine once at startup
        self.engine = RapidOCR()

    def predict(self, image_input, lang: str = "English") -> dict:
        """
        Run RapidOCR on either a file path (str) or a BGR/grayscale NumPy image array.
        """
        process = psutil.Process(os.getpid())
        mem_before = process.memory_info().rss / (1024 * 1024)

        if isinstance(image_input, str):
            img = cv2.imread(image_input)
            if img is None:
                raise FileNotFoundError(f"Could not read image: {image_input}")
        else:
            img = image_input

        if len(img.shape) == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

        start_time = time.perf_counter()
        result = self.engine(img)
        latency = time.perf_counter() - start_time

        extracted_lines = []
        if result is not None:
            # RapidOCR v3 returns a RapidOCROutput object with .txts attribute
            if hasattr(result, "txts") and result.txts:
                extracted_lines.extend(list(result.txts))
            elif isinstance(result, tuple) and result[0]:
                # Fallback for v2 tuple format: ([[box, text, score], ...], elapse)
                for line in result[0]:
                    if len(line) >= 2:
                        extracted_lines.append(str(line[1]))

        mem_after = process.memory_info().rss / (1024 * 1024)
        cleaned_text = " ".join(" ".join(extracted_lines).split())

        return {
            "engine": self.name,
            "text": cleaned_text,
            "latency_sec": round(latency, 4),
            "ram_delta_mb": round(max(0.0, mem_after - mem_before), 2),
        }


if __name__ == "__main__":
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print("Initializing RapidOCR (v3.10.0, 2026)...")
    engine = RapidOCREngine()

    eng_sample = os.path.join(project_root, "dataset", "original", "eng_01.png")
    hin_sample = os.path.join(project_root, "dataset", "original", "hin_01.png")

    print("--- Testing RapidOCR ---")
    print("English Result:", engine.predict(eng_sample, lang="English"))
    print("Hindi Result:  ", engine.predict(hin_sample, lang="Hindi"))