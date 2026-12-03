import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRAPHS_DIR = os.path.join(PROJECT_ROOT, "results", "graphs")
OUTPUT_PPTX = os.path.join(PROJECT_ROOT, "reports", "OCR_Benchmark_Presentation.pptx")

NAVY = RGBColor(24, 48, 89)
TEAL = RGBColor(27, 158, 119)
DARK_TEXT = RGBColor(33, 37, 41)
MUTED_TEXT = RGBColor(90, 98, 106)
LIGHT_BG = RGBColor(244, 246, 249)
BOX_FILL = RGBColor(235, 242, 250)
WHITE = RGBColor(255, 255, 255)


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title_text, subtitle_text=""):
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(12.1), Inches(0.55))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(25)
    p.font.bold = True
    p.font.color.rgb = NAVY

    if subtitle_text:
        sub_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.84), Inches(12.1), Inches(0.35))
        stf = sub_box.text_frame
        sp = stf.paragraphs[0]
        sp.text = subtitle_text
        sp.font.size = Pt(13.5)
        sp.font.color.rgb = MUTED_TEXT


def add_bullets(slide, bullets, left=0.6, top=1.4, width=12.1, height=5.5, font_size=16.5, space_after=11):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = f"\u2022 {lead}: "
            r1.font.bold = True
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = NAVY

            r2 = p.add_run()
            r2.text = rest
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = DARK_TEXT
        else:
            r = p.add_run()
            r.text = f"\u2022 {item}"
            r.font.size = Pt(font_size)
            r.font.color.rgb = DARK_TEXT


def add_chart_image(slide, filename, left, top, width=None, height=None):
    img_path = os.path.join(GRAPHS_DIR, filename)
    if os.path.exists(img_path):
        kwargs = {}
        if width is not None:
            kwargs["width"] = Inches(width)
        if height is not None:
            kwargs["height"] = Inches(height)
        slide.shapes.add_picture(img_path, Inches(left), Inches(top), **kwargs)


def add_flow_box(slide, left, top, width, height, title, body, fill_color=BOX_FILL, border_color=NAVY):
    shape = slide.shapes.add_shape(1, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1.5)

    tf = shape.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = title
    p1.font.bold = True
    p1.font.size = Pt(13.5)
    p1.font.color.rgb = NAVY

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(4)
    p2.text = body
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = DARK_TEXT


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Slide 1: Presentation Title and Names of All Team Members
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, NAVY)

    accent = s1.shapes.add_shape(1, Inches(0.8), Inches(1.4), Inches(1.5), Inches(0.08))
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()

    t_box = s1.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.7), Inches(2.2))
    ttf = t_box.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    tp.text = "Empirical Benchmarking of 2025\u20132026 Open-Source OCR Architectures Across Degraded English and Hindi Documents"
    tp.font.size = Pt(32)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    sub_p = ttf.add_paragraph()
    sub_p.space_before = Pt(12)
    sub_p.text = "CSET344: Image and Video Processing \u2014 Final Project Presentation"
    sub_p.font.size = Pt(18)
    sub_p.font.color.rgb = RGBColor(200, 218, 240)

    team_box = s1.shapes.add_textbox(Inches(0.8), Inches(4.3), Inches(11.7), Inches(1.6))
    tm_tf = team_box.text_frame
    tm_tf.word_wrap = True
    p_mem = tm_tf.paragraphs[0]
    p_mem.text = "Team Member: Ritik Kumar (S24CSEU1795)"
    p_mem.font.size = Pt(20)
    p_mem.font.bold = True
    p_mem.font.color.rgb = WHITE

    p_sup = tm_tf.add_paragraph()
    p_sup.space_before = Pt(8)
    p_sup.text = "Faculty Supervisor: Gaurav Kumar Dashondhi  |  School of CSET, Bennett University"
    p_sup.font.size = Pt(16)
    p_sup.font.color.rgb = RGBColor(220, 232, 246)

    meta_box = s1.shapes.add_textbox(Inches(0.8), Inches(6.2), Inches(11.7), Inches(0.7))
    mp = meta_box.text_frame.paragraphs[0]
    mp.text = "5 Engines (2025\u20132026)  \u2022  100 Bilingual Images  \u2022  5 Distortion Conditions  \u2022  1,000 Quantitative Runs"
    mp.font.size = Pt(14.5)
    mp.font.bold = True
    mp.font.color.rgb = TEAL

    # Slide 2: Motivation and Background of the Study
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s2, WHITE)
    add_header(s2, "Motivation and Background of the Study", "Bridging Capture Degradations and Multilingual Script Challenges in OCR")
    add_bullets(s2, [
        ("Real-World Document Degradations", "Scanned administrative forms and mobile captures suffer from sensor noise, focal blur, rotational skew, and low DPI resolution."),
        ("Devanagari (Hindi) Script Geometry", "Continuous horizontal top bars (shirorekha) and stacked vowel modifiers (matras) violate Latin character-segmentation assumptions."),
        ("2025\u20132026 Architectural Evolution", "Rapid emergence of CTC vision backbones (SVTRv2), ONNXRuntime toolkits, and Vision-Language Transformers shifts accuracy-latency trade-offs."),
        ("Research Gaps Addressed", "Standardizes evaluation across identical distorted bilingual inputs while isolating the true impact of OpenCV image restoration."),
    ])

    # Slide 3: Literature Review / Related Work
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s3, WHITE)
    add_header(s3, "Literature Review / Related Work", "Synthesis of Modern Two-Stage Pipelines and Vision-Language OCR Architectures")

    rows, cols = 6, 4
    table_shape = s3.shapes.add_table(rows, cols, Inches(0.6), Inches(1.4), Inches(12.1), Inches(5.3))
    table = table_shape.table
    headers = ["Engine / Reference", "Architecture Paradigm", "Detection & Recognition Backbone", "Key Literature Insight"]
    data = [
        ["OpenOCR v0.1.5\n(Du et al., ICCV 2025)", "CTC Vision Backbone", "DBNet + SVTRv2 / RepSVTR (ONNX)", "Multi-size resizing lets CTC match encoder-decoder speed & accuracy"],
        ["RapidOCR v3.10.0\n(RapidAI, 2026)", "Cross-Platform ONNX", "PP-OCRv6 Small DBNet + SVTR", "Lightweight CPU/edge deployment; default Latin/CJK weights"],
        ["PaddleOCR v3.7\n(Liao et al.; Du et al.)", "Industrial Two-Stage", "DBNet + SVTR (Dedicated en & hi)", "Adaptive differentiable binarization + patch mixing across 80+ scripts"],
        ["docTR v1.1.0\n(Mindee; Li et al.)", "Document CNN-RNN", "Reparameterized FAST + CRNN-VGG16", "High-speed document parsing, constrained to Latin character set"],
        ["SuryaOCR v0.17.1\n(Paruchuri; Li et al.)", "Vision Transformer", "SegFormer Layout + VLM Transformer", "Patch-level self-attention captures Devanagari matras across 90+ scripts"],
    ]

    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.bold = True
        p.font.size = Pt(13.5)
        p.font.color.rgb = WHITE

    for r_idx, row in enumerate(data, start=1):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = LIGHT_BG if r_idx % 2 == 1 else WHITE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(12.5)
            p.font.bold = (c_idx == 0)
            p.font.color.rgb = DARK_TEXT

    # Slide 4: Proposed Methodology (Block Diagram & Explanation)
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s4, WHITE)
    add_header(s4, "Proposed Methodology", "Dual-Pipeline Evaluation Architecture & Condition-Adaptive OpenCV Restoration")

    add_flow_box(s4, 0.6, 1.45, 5.4, 1.1, "Stage 1: Bilingual Corpus Synthesis", "10 EN + 10 HI passages \u00d7 5 conditions = 100 images")
    add_flow_box(s4, 0.6, 2.85, 2.55, 1.2, "Stage 2A: Raw Input", "Direct RGB array\n(500 runs)")
    add_flow_box(s4, 3.45, 2.85, 2.55, 1.2, "Stage 2B: OpenCV Restore", "Adaptive 3-branch filter\n(500 runs)", fill_color=RGBColor(230, 245, 240), border_color=TEAL)
    add_flow_box(s4, 0.6, 4.35, 5.4, 1.15, "Stage 3: 5 OCR Engine Wrappers (2025\u20132026)", "OpenOCR \u2022 RapidOCR \u2022 PaddleOCR \u2022 docTR \u2022 SuryaOCR")
    add_flow_box(s4, 0.6, 5.8, 5.4, 1.1, "Stage 4: Canonical Unicode NFC Scoring", "Levenshtein CER, WER, Accuracy %, Latency, RAM \u0394")

    add_bullets(s4, [
        ("Standard Restoration (original, rotated, blurry)", "Grayscale -> contour minimum-area skew estimation & affine deskewing -> CLAHE contrast -> unsharp masking."),
        ("Binary Denoising (noisy)", "3\u00d73 median + Gaussian filter (\u03c3=0.8) -> global Otsu binarization -> 2\u00d72 morphological opening."),
        ("Super-Resolution Upscaling (low_resolution)", "2\u00d7 bicubic spatial interpolation to restore stroke height (\u226520 px) + CLAHE sharpening."),
        ("Unicode NFC Normalization", "Canonical composition prevents false CER penalties on composite Devanagari matras and nukta glyphs."),
    ], left=6.35, top=1.45, width=6.4, height=5.5, font_size=14.5, space_after=12)

    # Slide 5: Dataset Description (Dataset & GitHub Links)
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s5, WHITE)
    add_header(s5, "Dataset Description & Repository Links", "Controlled 100-Image Bilingual Distortion Benchmark with Exact UTF-8 Ground Truth")

    add_bullets(s5, [
        ("Balanced Bilingual Ground Truth", "20 distinct passages (10 English technical/legal/financial; 10 Hindi Devanagari administrative/news/literary) stored in UTF-8."),
        ("5 Controlled Distortion Splits (20 images each)", "original (clean 300 DPI, 1200\u00d7450 px), noisy (Gaussian \u03c3=25 + 2% salt-and-pepper), blurry (5\u00d75 Gaussian, \u03c3=2.0), rotated (\u00b15\u00b0 to \u00b18\u00b0 skew), and low_resolution (0.45\u00d7 downsampling)."),
        ("Total Experimental Matrix", "100 images \u00d7 2 input modes (Raw vs. Preprocessed) \u00d7 5 engines = 1,000 logged benchmark runs."),
    ], left=0.6, top=1.4, width=12.1, height=3.4, font_size=15.5, space_after=10)

    link_box = s5.shapes.add_shape(1, Inches(0.6), Inches(4.85), Inches(12.1), Inches(2.0))
    link_box.fill.solid()
    link_box.fill.fore_color.rgb = BOX_FILL
    link_box.line.color.rgb = NAVY
    link_box.line.width = Pt(1.5)

    ltf = link_box.text_frame
    ltf.word_wrap = True
    lp1 = ltf.paragraphs[0]
    lp1.text = "Project Code, Benchmark Logs & Dataset Links:"
    lp1.font.bold = True
    lp1.font.size = Pt(16)
    lp1.font.color.rgb = NAVY

    lp2 = ltf.add_paragraph()
    lp2.space_before = Pt(8)
    lp2.text = "\u2022 GitHub Repository:  https://github.com/RitikKumarS24/OCR-Comparison-Project"
    lp2.font.size = Pt(14.5)
    lp2.font.bold = True
    lp2.font.color.rgb = TEAL

    lp3 = ltf.add_paragraph()
    lp3.space_before = Pt(6)
    lp3.text = "\u2022 Dataset & Ground Truth Folder:  https://github.com/RitikKumarS24/OCR-Comparison-Project/tree/main/dataset"
    lp3.font.size = Pt(14)
    lp3.font.color.rgb = DARK_TEXT

    lp4 = ltf.add_paragraph()
    lp4.space_before = Pt(6)
    lp4.text = "\u2022 1,000-Run CSV Logs & Summary Tables:  https://github.com/RitikKumarS24/OCR-Comparison-Project/tree/main/results"
    lp4.font.size = Pt(14)
    lp4.font.color.rgb = DARK_TEXT

    # Slide 6: Experimental Results (1/3)
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s6, WHITE)
    add_header(s6, "Experimental Results (1/3): Cross-Language Accuracy & Ablation", "SuryaOCR & PaddleOCR Tie on English (99.79%); SuryaOCR Leads Hindi (97.71%)")
    add_chart_image(s6, "01_accuracy_by_engine_language.png", left=0.5, top=1.45, width=6.1)
    add_chart_image(s6, "02_raw_vs_preprocessed_impact.png", left=6.7, top=1.45, width=6.1)
    add_bullets(s6, [
        ("English Leaders", "SuryaOCR & PaddleOCR tie at 99.79% preprocessed accuracy (0.0021 CER); docTR (94.55%) & OpenOCR (93.55%) lead lightweight engines."),
        ("Hindi (Devanagari) Dominance", "SuryaOCR reaches 97.71% raw accuracy (+9.83% over PaddleOCR's 87.88%); OpenCV deskewing cuts PaddleOCR Hindi CER by 24.25%."),
    ], left=0.6, top=5.55, width=12.1, height=1.6, font_size=14, space_after=6)

    # Slide 7: Experimental Results (2/3)
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s7, WHITE)
    add_header(s7, "Experimental Results (2/3): Distortion Robustness & Qualitative Errors", "Condition-Wise Breakdown Across Original, Noisy, Blurry, Rotated & Low-Resolution Splits")
    add_chart_image(s7, "03_robustness_by_condition_heatmap.png", left=0.5, top=1.45, width=7.6)
    add_bullets(s7, [
        ("Transformer Resilience", "SuryaOCR holds >95.9% accuracy across every condition, including blurry (97.8% HI) and \u00b17\u00b0 skew (99.0% HI)."),
        ("Matra Merging Under Blur", "PaddleOCR Hindi accuracy drops to 75.7% on blurry scans when defocus merges i-matra / ii-matra hooks into shirorekha."),
        ("OOV Script Mapping", "docTR (13.7%) & RapidOCR (3.7%) map Devanagari stems onto Latin look-alikes ('wche TOTR'); OpenOCR filters non-Latin blocks."),
    ], left=8.3, top=1.5, width=4.5, height=5.5, font_size=14, space_after=10)

    # Slide 8: Experimental Results (3/3)
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s8, WHITE)
    add_header(s8, "Experimental Results (3/3): Speed-Accuracy Pareto & Error Granularity", "Throughput vs. Precision Trade-Offs and Character-to-Word Error Amplification")
    add_chart_image(s8, "04_speed_vs_accuracy_pareto.png", left=0.5, top=1.45, width=6.1)
    add_chart_image(s8, "05_cer_wer_comparison.png", left=6.7, top=1.45, width=6.1)
    add_bullets(s8, [
        ("Pareto Frontier", "docTR (0.21s) & OpenOCR (0.35s) define sub-second CPU English throughput; SuryaOCR (2.67s on RTX 3050) defines the multilingual frontier."),
        ("CER-to-WER Amplification", "Single character substitutions inflate word-level errors by 3\u00d7\u20137\u00d7; PaddleOCR (0.0138 WER) & SuryaOCR (0.0214 WER) preserve >97.8% whole words."),
    ], left=0.6, top=5.55, width=12.1, height=1.6, font_size=14, space_after=6)

    # Slide 9: Conclusion and Future Scope
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9, WHITE)
    add_header(s9, "Conclusion and Future Scope", "Actionable Engineering Guidelines and Next Research Directions")
    add_bullets(s9, [
        ("Conclusion 1 \u2014 Bilingual & Devanagari Leader", "SuryaOCR v0.17.1 is the optimal engine for English-Hindi archives and degraded scans (99.79% EN / 97.71% HI)."),
        ("Conclusion 2 \u2014 Sub-Second Latin Throughput", "docTR v1.1.0 (0.21s) and OpenOCR v0.1.5 (0.35s) deliver real-time CPU inference (<6 MB RAM delta) for English-only pipelines."),
        ("Conclusion 3 \u2014 Architecture-Aware Preprocessing", "Apply OpenCV deskewing before PaddleOCR on skewed Hindi scans (-24.25% CER), but feed raw RGB frames to Vision Transformers."),
        ("Future Scope", "(1) Build a script- and confidence-aware hybrid router; (2) replace global Otsu thresholding with learned NAFNet restoration; (3) expand to multi-column tables and handwritten Devanagari."),
    ])

    # Slide 10: References
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s10, WHITE)
    add_header(s10, "References", "Key Foundational Papers and 2025\u20132026 Open-Source OCR Toolkits")
    add_bullets(s10, [
        "[1] M. Liao et al., \"Real-time scene text detection with differentiable binarization,\" Proc. AAAI, vol. 34, pp. 11474\u201311481, 2020.",
        "[2] Y. Du et al., \"SVTR: Scene text recognition with a single visual model,\" Proc. IJCAI, pp. 884\u2013890, 2022.",
        "[3] Y. Du et al., \"SVTRv2: CTC beats encoder-decoder models in scene text recognition,\" Proc. IEEE/CVF ICCV, 2025.",
        "[4] FVL Lab, \"OpenOCR: Practical OCR system based on SVTRv2 (v0.1.5),\" GitHub, 2026. https://github.com/Topdu/OpenOCR",
        "[5] RapidAI, \"RapidOCR: Cross-platform ONNXRuntime OCR toolkit (v3.10.0),\" GitHub, 2026. https://github.com/RapidAI/RapidOCR",
        "[6] Mindee, \"docTR: Document Text Recognition (v1.1.0),\" GitHub, 2025. https://github.com/mindee/doctr",
        "[7] V. Paruchuri, \"Surya: Multilingual document OCR and layout analysis toolkit (v0.17.1),\" GitHub, 2025. https://github.com/VikParuchuri/surya",
        "[8] L. Chen et al., \"Simple baselines for image restoration (NAFNet),\" Proc. ECCV, pp. 17\u201333, 2022.",
    ], left=0.6, top=1.38, width=12.1, height=5.8, font_size=13.5, space_after=8)

    prs.save(OUTPUT_PPTX)
    print(f"Presentation saved successfully -> {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_presentation()
