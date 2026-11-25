import os
import json
import time
import tempfile
import psutil
import cv2
from openocr import OpenOCR


class OpenOCREngine:
    """Wrapper for OpenOCR (v0.1.5, Feb 2026) — DBNet + SVTRv2 / RepSVTR architecture."""

    def __init__(self):
        self.name = "OpenOCR"
        self.engine = OpenOCR(mode="mobile", backend="onnx")

    def predict(self, image_input, lang: str = "English") -> dict:
        """
        Run OpenOCR on either a file path (str) or a BGR/grayscale NumPy image array.
        """
        process = psutil.Process(os.getpid())
        mem_before = process.memory_info().rss / (1024 * 1024)

        temp_path = None
        if isinstance(image_input, str):
            img_path = image_input
        else:
            img = image_input
            if len(img.shape) == 2:
                img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
            fd, temp_path = tempfile.mkstemp(suffix=".png")
            os.close(fd)
            cv2.imwrite(temp_path, img)
            img_path = temp_path

        try:
            start_time = time.perf_counter()
            result, _ = self.engine(image_path=img_path)
            latency = time.perf_counter() - start_time
        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

        extracted_lines = []
        if result:
            for item in result:
                if isinstance(item, str):
                    if "\t" in item:
                        try:
                            json_part = item.split("\t", 1)[1]
                            preds = json.loads(json_part)
                            for p in preds:
                                if isinstance(p, dict) and "transcription" in p:
                                    extracted_lines.append(p["transcription"])
                        except Exception:
                            extracted_lines.append(item)
                    else:
                        extracted_lines.append(item)
                elif isinstance(item, list):
                    for sub in item:
                        if isinstance(sub, dict) and "transcription" in sub:
                            extracted_lines.append(sub["transcription"])
                        elif isinstance(sub, (list, tuple)) and len(sub) >= 1:
                            extracted_lines.append(str(sub[0]))
                elif isinstance(item, dict) and "transcription" in item:
                    extracted_lines.append(item["transcription"])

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
    print("Initializing OpenOCR (v0.1.5, Feb 2026)...")
    engine = OpenOCREngine()

    eng_sample = os.path.join(project_root, "dataset", "original", "eng_01.png")
    hin_sample = os.path.join(project_root, "dataset", "original", "hin_01.png")

    print("--- Testing OpenOCR ---")
    print("English Result:", engine.predict(eng_sample, lang="English"))
    print("Hindi Result:  ", engine.predict(hin_sample, lang="Hindi"))