# Xiangqi (Chinese Chess) AI Vision Pipeline & Detection System

> **An end-to-end Computer Vision ETL, Data Engineering, and Object Detection pipeline for automated Chinese Chess (Xiangqi) board and piece recognition.**

---

## Demo Video

Watch the system in action detecting and classifying Xiangqi pieces:

<video src="project/docs/others/demo_prediction_video.mp4" controls width="100%"></video>

*(If your browser does not support inline video playback, you can view the demo video directly at [`project/docs/others/demo_prediction_video.mp4`](./project/docs/others/demo_prediction_video.mp4))*

---

## Key Achievements & Methodology Highlights

* **Medallion Architecture ETL Pipeline**: Built a robust multi-stage data processing pipeline (`sources` $\rightarrow$ `bronze` $\rightarrow$ `silver` $\rightarrow$ `gold`) ingesting raw multi-hour chess videos from YouTube/TikTok and Roboflow datasets.
* **Advanced Dataset Engineering (`experiments.ipynb`)**: Developed a 5-tier dataset transformation pipeline converting raw bounding box detections into standardized piece classifiers and detection datasets:
  * **Color-to-Grayscale & CLAHE Enhancement**: Converted cropped piece images to grayscale and applied Contrast Limited Adaptive Histogram Equalization (`clipLimit=2.0`, `tileGridSize=(4, 4)`) to emphasize character strokes over distracting background and color variations.
  * **14-Class to 7-Class Mapping**: Unified color-specific pieces (e.g., `red_general` / `black_general`) into 7 core piece categories (`general`, `advisor`, `elephant`, `horse`, `chariot`, `cannon`, `soldier`).
  * **Production Dataset Scale (Dataset 5)**: Curated a robust dataset totaling **16,881 cropped images** partitioned into **13,703 Train**, **1,670 Validation**, and **1,508 Test** samples.
* **Exploratory Data Analysis (EDA) & Deduplication**: Addressed high-resolution video redundancy ($720\times1280$ at $30\text{ FPS}$, $>2$ hours per match) by analyzing pixel-level variance and lighting outliers via Q3 thresholding ($191.25$ intensity diff).

---

## Dataset Distribution & Results (`experiments.ipynb`)

| Piece Class | Train | Val | Test | Total |
| :--- | :---: | :---: | :---: | :---: |
| **General** (`general`) | 1,052 | 129 | 111 | **1,292** |
| **Advisor** (`advisor`) | 1,687 | 209 | 196 | **2,092** |
| **Elephant** (`elephant`) | 1,844 | 225 | 209 | **2,278** |
| **Horse** (`horse`) | 1,750 | 211 | 193 | **2,154** |
| **Chariot** (`chariot`) | 1,726 | 206 | 188 | **2,120** |
| **Cannon** (`cannon`) | 1,635 | 200 | 186 | **2,021** |
| **Soldier** (`soldier`) | 4,009 | 490 | 425 | **4,924** |
| **Total** | **13,703** | **1,670** | **1,508** | **16,881** |

---

## System Architecture & Workflow

##Pipeline Architecture Overview
```mermaid
graph TD
    A[Sources: YouTube / TikTok / Roboflow] -->|Collectors| B[Bronze: Raw Videos & Datasets]
    B -->|Preprocessors| C[Silver: Filtered Frames & Annotations]
    C -->|Featurizers| D[Gold: YOLO-Ready Training Datasets]
    D -->|experiments.ipynb| E[Model Training, CLAHE & Evaluation]
```

##Visual Artifacts
* **Pipeline Methodology**: `project/docs/others/report_figures/methodology_pipeline.drawio.png`
* **Model Inference Demo**: `project/docs/others/report_figures/methodology_model_result_demo.png`
* **Training Confusion Matrix**: `project/docs/others/report_figures/numerical_results_confusion_matrix.png`

---

## Core Pipeline Modules (`project/src/`)

1. **Config (`src/config/`)**: Centralized configuration management for paths, hyperparameters, and environment variables.
2. **Collectors (`src/collectors/`)**: Ingests raw video streams using `yt-dlp` (with custom time ranges and bounding box region clipping) and Roboflow datasets into the `bronze` layer.
3. **Preprocessors (`src/preprocessors/`)**: Extracts non-duplicate frames, performs sub-frame cropping for dual-board matches, and structures annotations into YOLOv8 format (`silver` layer).
4. **Featurizers (`src/featurizers/`)**: Prepares and packages gold-standard datasets for model experimentation.
5. **Experiments (`src/experiments/experiments.ipynb`)**: Colab notebook handling dataset zips, YOLO-cls / YOLO-det conversions, CLAHE contrast enhancement, and training metric tracking.

---

## Tech Stack

* **Language**: Python 3.11+
* **Deep Learning & CV**: PyTorch, Ultralytics YOLOv8, OpenCV (`cv2`), ONNX Runtime
* **Data Engineering**: `yt-dlp`, `pandas`, `numpy`, `PyYAML`, Roboflow SDK
* **Visualization**: Matplotlib, Seaborn

---

## Installation & Quick Start

1. **Navigate to Project Directory**:
   ```bash
   cd project
   ```

2. **Set Up Python Virtual Environment**:
   ```bash
   python -m venv .venv
   .venv/Scripts/Activate  # On Windows PowerShell
   ```

3. **Install Package & Dependencies**:
   ```bash
   pip install -e .
   ```
   *(Note: Ensure **FFmpeg** is installed and its `bin/` path is configured in your `.env` file for `yt-dlp` video downloading).*

4. **Configure Environment**:
   ```bash
   cp .env.example .env
   ```

5. **Run the Main Pipeline**:
   ```bash
   python -m src.main
   ```

---

## License

Developed as part of **IT3150 - Project I** at Hanoi University of Science and Technology (HUST).
