# BirdNest Biscayne Detection

**Colonial Bird Nest Detection — Biscayne National Park Aerial Monitoring 2010–2024**

Source code and documentation for a YOLOv5-based computer vision model that detects colonial bird nests in aerial survey imagery across Biscayne National Park.

This repository is part of the FIU GIS Center / Coloniel Bird Computer Vision project. The full dataset (survey images, annotations, flight metadata, and model weights) is published separately on Harvard Dataverse.

---

## Repository Structure

```
birdnest-biscayne-detection/
├── notebooks/
│   ├── 01_data_preprocessing.ipynb     # Label generation from circled images (OpenCV → YOLO)
│   ├── 02_model_training.ipynb         # YOLOv5 training and inference (final run)
│   └── archive/                        # Earlier development versions
│
├── scripts/
│   └── image_preprocessing.txt         # Image preprocessing notes and instructions
│
├── webapp/                             # Flask inference demo (local deployment)
│   ├── app.py                          # Flask app entry point
│   ├── predictor.py                    # YOLOv5 inference wrapper
│   ├── requirements.txt                # Webapp dependencies
│   ├── run_waitress.py                 # Production server launcher (Waitress)
│   ├── templates/index.html            # Upload + results UI
│   └── models/README.md               # Instructions for downloading model weights
│
├── model/
│   ├── config/
│   │   ├── hyp.yaml                    # Training hyperparameters
│   │   └── opt.yaml                    # Training options (final run)
│   ├── evaluation/
│   │   ├── results.csv                 # Per-epoch training metrics
│   │   ├── results.png                 # Training curves
│   │   ├── confusion_matrix.png
│   │   ├── F1_curve.png, PR_curve.png, P_curve.png, R_curve.png
│   └── README.md                       # Model weights download link (Dataverse)
│
├── requirements.txt                    # Top-level dependencies (notebooks + training)
├── DATA_DICTIONARY.md                  # Field and class definitions
└── README.md                           # This file
```

---

## Project Overview

This project applies deep learning (YOLOv5) to detect bird nests in aerial survey images collected over Biscayne National Park from 2010 to 2024. The dataset spans 15 years of annual surveys across multiple island locations, with bounding box annotations for nest locations.

**Model**: YOLOv5s6 fine-tuned on aerial nest imagery  
**Training hardware**: AWS SageMaker ml.g5.12xlarge (4x NVIDIA A10G, ~4 hours)  
**CRS**: NAD 1983 StatePlane Florida East (EPSG:2236)

---

## Reproducing the Model

1. **Get the data**: Download survey images, annotations, and split files from Harvard Dataverse
2. **Install dependencies**: PyTorch + Ultralytics YOLOv5
3. **Run training**:
   ```bash
   python train.py --img 1920 --batch 16 --epochs 50 --data birdnest.yaml --weights yolov5s6.pt
   ```
4. **Or follow**: `notebooks/Final_code.ipynb` for the full end-to-end workflow

---

## Full Dataset

The complete dataset including survey images, YOLO annotations, flight survey metadata, and model weights is available on Harvard Dataverse:

> *(Dataverse URL — to be added upon publication)*

---

## License

Public domain (CC0 1.0).

---

## Contact

FIU GIS Center — Coloniel Bird Computer Vision Project  
Project lead: Keven (Boyuan Guan) — bguan@fiu.edu
