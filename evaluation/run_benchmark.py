import os
import sys
import gc
import pandas as pd
from tqdm import tqdm

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from evaluation.metrics import compute_ocr_metrics
from preprocessing.image_preprocessor import preprocess_pipeline
from ocr_engines.openocr_engine import OpenOCREngine
from ocr_engines.rapidocr_engine import RapidOCREngine

DISTORTION_CONDITIONS = [
    ("original", "standard"),
    ("noisy", "binary"),
    ("blurry", "standard"),
    ("rotated", "standard"),
    ("low_resolution", "low_res"),
]


def run_incremental_2026_benchmark():
    metadata_path = os.path.join(PROJECT_ROOT, "dataset", "metadata.csv")
    if not os.path.exists(metadata_path):
        raise FileNotFoundError(f"Missing dataset metadata at {metadata_path}")

    df_meta = pd.read_csv(metadata_path)
    print(f"Loaded {len(df_meta)} base samples across {len(DISTORTION_CONDITIONS)} conditions ({len(df_meta) * len(DISTORTION_CONDITIONS)} total images).")

    samples = []
    for condition, prep_mode in DISTORTION_CONDITIONS:
        for _, row in df_meta.iterrows():
            sample_id = str(row["sample_id"])
            image_file = str(row["image_file"])
            gt_file = str(row["ground_truth_file"])
            language = str(row["language"])
            doc_category = str(row["category"])

            abs_img = os.path.join(PROJECT_ROOT, "dataset", condition, image_file)
            abs_gt = os.path.join(PROJECT_ROOT, "dataset", "ground_truth", gt_file)

            if not os.path.exists(abs_img):
                raise FileNotFoundError(f"Missing image: {abs_img}")
            with open(abs_gt, "r", encoding="utf-8") as f:
                gt_text = f.read().strip()

            proc_img = preprocess_pipeline(abs_img, mode=prep_mode)

            samples.append({
                "sample_id": sample_id,
                "image_file": image_file,
                "condition": condition,
                "doc_category": doc_category,
                "language": language,
                "abs_img": abs_img,
                "proc_img": proc_img,
                "gt_text": gt_text,
            })

    # Load existing 600 rows for PaddleOCR, docTR, and SuryaOCR
    raw_csv_path = os.path.join(PROJECT_ROOT, "results", "raw_outputs", "benchmark_results.csv")
    if os.path.exists(raw_csv_path):
        df_existing = pd.read_csv(raw_csv_path)
        kept_engines = ["PaddleOCR", "docTR", "SuryaOCR"]
        df_kept = df_existing[df_existing["engine"].isin(kept_engines)].copy()
        all_records = df_kept.to_dict(orient="records")
        print(f"Preserved {len(all_records)} existing benchmark rows for {kept_engines}.")
    else:
        all_records = []

    # Run only the 2 new 2026 engines (200 runs each = 400 new runs)
    engine_factories = [
        ("OpenOCR", OpenOCREngine),
        ("RapidOCR", RapidOCREngine),
    ]

    for engine_label, factory in engine_factories:
        print("\n==============================================")
        print(f"Loading 2026 Engine: {engine_label}")
        print("==============================================")
        engine = factory()

        # Warm-up inference
        _ = engine.predict(samples[0]["abs_img"], lang=samples[0]["language"])

        for pipeline_type in ["raw", "preprocessed"]:
            desc = f"{engine_label} [{pipeline_type}]"
            for sample in tqdm(samples, desc=desc, ncols=90):
                inp = sample["abs_img"] if pipeline_type == "raw" else sample["proc_img"]
                try:
                    pred = engine.predict(inp, lang=sample["language"])
                    pred_text = pred["text"]
                    latency = pred["latency_sec"]
                    ram_mb = pred["ram_delta_mb"]
                except Exception as exc:
                    pred_text = ""
                    latency = 0.0
                    ram_mb = 0.0
                    print(f"\n[WARN] {engine_label} failed on {sample['condition']}/{sample['image_file']}: {exc}")

                scores = compute_ocr_metrics(
                    reference=sample["gt_text"],
                    hypothesis=pred_text,
                    lang=sample["language"],
                )

                all_records.append({
                    "engine": engine_label,
                    "pipeline": pipeline_type,
                    "sample_id": sample["sample_id"],
                    "image_file": sample["image_file"],
                    "condition": sample["condition"],
                    "doc_category": sample["doc_category"],
                    "language": sample["language"],
                    "ground_truth": sample["gt_text"],
                    "predicted_text": pred_text,
                    "cer": scores["cer"],
                    "wer": scores["wer"],
                    "char_accuracy_pct": scores["char_accuracy_pct"],
                    "word_accuracy_pct": scores["word_accuracy_pct"],
                    "latency_sec": latency,
                    "ram_delta_mb": ram_mb,
                })

        # Save incremental checkpoint
        pd.DataFrame(all_records).to_csv(raw_csv_path, index=False, encoding="utf-8-sig")
        print(f"Saved checkpoint ({len(all_records)} total rows) -> {raw_csv_path}")

        del engine
        gc.collect()

    df_results = pd.DataFrame(all_records)
    summary_path = os.path.join(PROJECT_ROOT, "results", "summary_by_engine.csv")
    summary = (
        df_results.groupby(["engine", "pipeline", "language"], as_index=False)
        .agg(
            avg_cer=("cer", "mean"),
            avg_wer=("wer", "mean"),
            avg_char_acc=("char_accuracy_pct", "mean"),
            avg_word_acc=("word_accuracy_pct", "mean"),
            avg_latency_sec=("latency_sec", "mean"),
            avg_ram_mb=("ram_delta_mb", "mean"),
        )
        .round(4)
    )
    summary.to_csv(summary_path, index=False, encoding="utf-8-sig")

    print("\n================ 2025-2026 BENCHMARK COMPLETE ================")
    print(summary.to_string(index=False))
    print(f"\nFull 1,000-row results saved to: {raw_csv_path}")
    print(f"Updated summary table saved to:  {summary_path}")


if __name__ == "__main__":
    run_incremental_2026_benchmark()