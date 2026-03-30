# Model Files

This directory should contain the YOLOv5 model weights for bird nest detection.

## Required File

- `best.pt` - YOLOv5s6 trained model (~42MB)

## How to Get the Model

### Option 1: Copy from FIU Network Share
```powershell
copy "\\dpantherfi03.ad.fiu.edu\data1-projects\2024\Coloniel_bird_Computer_vision\5-Output(Models)\04192025_normalized_m\weights\best.pt" .
```

### Option 2: Download from GitLab Releases (if available)
Check the GitLab releases page for pre-packaged model files.

## Model Information

- **Architecture**: YOLOv5s6
- **Training**: AWS SageMaker, 50 epochs, normalized dataset
- **Classes**: occupied, eggs, chicks, non-occupied
- **Best mAP@0.5**: ~0.44
- **Input Size**: 1280×1280 (default)

## Note

The model file is not committed to git due to its size. You must manually copy it before running the application.

