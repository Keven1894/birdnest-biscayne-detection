## BirdNest Web App (Upload → Detect → Visual Result)

This is a lightweight web application for NPS staff to upload aerial photos and receive bird nest detections visually.

### Features

- Upload a single image (JPG/PNG)
- Run inference using the configured model
- Display the labeled image
- Provide a downloadable JSON result (boxes/classes/confidence)

### Model Setup

**The model file (`models/best.pt`) is not included in git** due to its size (~42MB).

Copy it from the FIU network share before running:
```bash
# PowerShell
copy "\\dpantherfi03.ad.fiu.edu\data1-projects\2024\Coloniel_bird_Computer_vision\5-Output(Models)\04192025_normalized_m\weights\best.pt" webapp\models\
```

### Configuration (Optional)

The app uses sensible defaults, but can be configured via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `BIRDNEST_MODEL_PATH` | `./models/best.pt` | Path to YOLO weights |
| `BIRDNEST_YOLOV5_DIR` | `./yolov5` | Local YOLOv5 code directory |
| `BIRDNEST_CONF` | `0.25` | Confidence threshold |
| `BIRDNEST_IMG_SIZE` | `1280` | Inference image size |
| `MAX_CONTENT_LENGTH_MB` | `32` | Max upload size (MB) |

### Install

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash
pip install -r requirements.txt
```

Notes:
- `ultralytics` requires `torch`. If `torch` is not already installed in your environment, install it following the official PyTorch instructions for your platform.

### Run

```bash
cd webapp
export BIRDNEST_MODEL_PATH='//dpantherfi03.ad.fiu.edu/data1-projects/2024/Coloniel_bird_Computer_vision/5-Output(Models)/04192025_normalized_m/weights/best.pt'
python app.py
```

Then open `http://127.0.0.1:5000`.

### Production Deployment

#### Option 1: Windows IIS (Recommended for FIU)

See **[DEPLOY-IIS.md](DEPLOY-IIS.md)** for detailed instructions on deploying to Windows Server with IIS.

Quick summary:
1. Install Python 3.11+ and HttpPlatformHandler on the server
2. Copy webapp files to `C:\inetpub\wwwroot\birdnest`
3. Configure `web.config` with correct Python path and model location
4. Create IIS site/application pointing to the directory
5. Ensure IIS identity has access to the model network share

#### Option 2: Waitress (Simple Windows Service)

```bash
pip install waitress
python wsgi.py  # Runs on http://0.0.0.0:5000
```

Use [NSSM](https://nssm.cc/) to run as a Windows service.

### API Endpoint

For programmatic access:

```bash
curl -X POST -F "file=@image.jpg" http://localhost:5000/api/predict
```

Response:
```json
{
  "summary": {"num_detections": 3},
  "labeled_image_url": "http://localhost:5000/static/results/image-xxx.jpg",
  "result_json_url": "http://localhost:5000/static/results/image-xxx.json"
}
```


