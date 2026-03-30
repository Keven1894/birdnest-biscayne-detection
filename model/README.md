# Model

## Weights

The trained model weights (`best.pt`, YOLOv5s6, 15.4 MB) are available for download from the Dataverse dataset record.

**Dataverse DOI**: (will be updated after publication)

To use with the webapp:
```
cp /path/to/best.pt webapp/models/best.pt
cd webapp && pip install -r requirements.txt
python run_waitress.py
```

## Performance

- Architecture: YOLOv5s6
- Training: SageMaker ml.g5.12xlarge (4x NVIDIA A10G)
- Dataset: 15,759 images (80/10/10 train/val/test split)
- **mAP@0.5 = 0.458**
- Classes: occupied nest, egg, chick, non-occupied nest

See `evaluation/` for full training curves and confusion matrix.
