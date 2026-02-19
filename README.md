# BirdNest Biscayne Detection

**Colonial Bird Nest Detection — Biscayne National Park Aerial Monitoring 2010–2024**

Source code and documentation for a YOLOv5-based computer vision model that detects colonial bird nests in aerial survey imagery across Biscayne National Park.

This repository is part of the FIU GIS Center / Coloniel Bird Computer Vision project. The full dataset (survey images, annotations, flight metadata, and model weights) is published separately on Harvard Dataverse.

---

## Repository Structure

```
birdnest-biscayne-detection/
├── notebooks/
│   ├── birdnestcv.ipynb                # Initial CV experiments
│   ├── birdnestcv_1.ipynb              # Updated detection pipeline
│   ├── data_preprocessing.ipynb        # Image validation, label verification, split generation
│   ├── data_preprocessing_new.ipynb    # Updated preprocessing with quality checks
│   └── Final_code.ipynb                # Final consolidated training and inference code
│
├── scripts/
│   ├── image_preprocessing.txt         # Preprocessing instructions
│   └── 0-fromKeven/                    # File integrity and comparison utilities
│       ├── fileCheck.py                # Verify image-label file pairs
│       ├── fileCheck_onlyName.py       # Filename consistency check
│       ├── fileCheck_wrongName.py      # Identify misnamed files
│       ├── filesCompare.py             # Compare file sets between directories
│       ├── filesCompare_uncircled.py   # Compare annotated vs. unannotated image sets
│       ├── fileSum.py                  # Summary statistics of the dataset
│       └── mismatched.py               # Identify mismatched records
│
├── DATA_DICTIONARY.md                  # Field and class definitions
├── dataverse_metadata.json             # Dataverse-compatible metadata record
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
