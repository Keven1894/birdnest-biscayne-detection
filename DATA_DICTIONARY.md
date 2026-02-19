# Data Dictionary -- Colonial Bird Nest Detection Dataset (v2)

## 1. Image Files

### File Format
- **Type**: JPEG (.jpg / .JPG)
- **Color space**: RGB (3 channels)
- **Average file size**: ~6.7 MB
- **Source**: Aerial helicopter photography (oblique angle)
- **Total images**: 15,759

### Filename Patterns

**Primary pattern**: `{DATE}_BISC_BirdFlight_{LOCATION}_{SEQUENCE}_copy.jpg`

**Alternate pattern** (some 2018-2019 flights): `{DATE}_BirdFlight_{LOCATION}_{SEQUENCE}_copy.jpg`

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| DATE | String (8 chars) | Survey flight date in YYYYMMDD or MMDDYYYY format | `20240507` |
| BISC | Constant (optional) | Biscayne National Park identifier | `BISC` |
| BirdFlight | Constant | Indicates bird monitoring survey flight | `BirdFlight` |
| LOCATION | String (2-20 chars) | Colony/island code identifying the nesting site | `ARKE` |
| SEQUENCE | Integer (3-4 digits) | Sequential image number within the flight | `0112` |
| _copy | Constant suffix | Indicates this is a processed copy of the original image | `_copy` |

### Data Splits

| Split | Purpose | Image Count | Percentage |
|-------|---------|-------------|------------|
| train | Model training | 12,609 | 80.0% |
| test | Final evaluation (held out) | 1,575 | 10.0% |
| valid | Hyperparameter tuning and validation | 1,575 | 10.0% |

---

## 2. Annotation Files

### File Format
- **Type**: Plain text (.txt), one file per image
- **Format**: YOLO object detection format
- **Encoding**: UTF-8
- **Delimiter**: Space-separated values
- **One line per detected object**

### Annotation Fields

Each line in a label file contains 5 space-separated values:

| Position | Field | Type | Range | Description |
|----------|-------|------|-------|-------------|
| 1 | class_id | Integer | 0-3 | Object class identifier |
| 2 | x_center | Float | 0.0-1.0 | Bounding box center X coordinate, normalized by image width |
| 3 | y_center | Float | 0.0-1.0 | Bounding box center Y coordinate, normalized by image height |
| 4 | width | Float | 0.0-1.0 | Bounding box width, normalized by image width |
| 5 | height | Float | 0.0-1.0 | Bounding box height, normalized by image height |

### Class Definitions

| class_id | Label | Description |
|----------|-------|-------------|
| 0 | occupied | Nest with at least one adult bird present, indicating active nesting |
| 1 | eggs | Nest containing visible eggs but no adult bird present |
| 2 | chicks | Nest containing one or more chicks (juvenile birds) |
| 3 | non-occupied | Visible nest structure with no birds, eggs, or chicks present |

### Class Distribution (Ground Truth Labels)

| class_id | Label | Count | Percentage |
|----------|-------|-------|------------|
| 0 | occupied | 138,400 | 85.6% |
| 1 | eggs | 3,611 | 2.2% |
| 2 | chicks | 8,495 | 5.3% |
| 3 | non-occupied | 11,238 | 6.9% |
| | **Total** | **161,744** | **100%** |

Average annotations per image: ~10.3

### Annotation Notes

- An image may contain zero or more annotations (lines)
- Images with no detectable nests have empty label files
- Bounding box coordinates are normalized to the image dimensions (0.0 = left/top edge, 1.0 = right/bottom edge)
- Original NPS annotations were circles drawn by trained observers; these were converted to minimum bounding rectangles for YOLO format

---

## 3. image_index.csv (Tabular Image Index)

One row per image (15,759 rows). The key file for filtering and subsetting the dataset.

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| filename | string | Original image filename | `05242018_BISC_BirdFlight_ARKE_0112_copy.jpg` |
| label_filename | string | Corresponding YOLO label filename | `05242018_BISC_BirdFlight_ARKE_0112_copy.txt` |
| flight_date | date (ISO 8601) | Survey flight date | `2018-05-24` |
| year | integer | Year | `2018` |
| month | integer | Month | `5` |
| location_raw | string | Location code as it appears in the filename | `ARKE` |
| location_standard | string | Standardized canonical location name | `Arsenicker Key` |
| sequence | integer | Image sequence number within the flight | `112` |
| split | string (enum) | train, test, or valid | `train` |
| num_annotations | integer | Total bounding boxes in label file | `4` |
| num_occupied | integer | Count of class 0 annotations | `3` |
| num_eggs | integer | Count of class 1 annotations | `0` |
| num_chicks | integer | Count of class 2 annotations | `1` |
| num_non_occupied | integer | Count of class 3 annotations | `0` |
| has_annotations | boolean | TRUE if num_annotations >= 1 | `TRUE` |
| image_path_v2 | string | Reorganized image path (year/location/) | `images/2018/ArsenickerKey/...` |
| label_path_v2 | string | Reorganized label path | `annotations/2018/ArsenickerKey/...` |

---

## 4. flight_survey_log.csv (Flight Survey Log)

One row per unique flight date (117 rows). Aggregated from image_index.csv.

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| flight_date | date (ISO 8601) | Survey date | `2018-05-24` |
| year | integer | Year | `2018` |
| month | integer | Month | `5` |
| season | string (enum) | winter, spring, summer, fall | `spring` |
| locations_visited | string | Comma-separated canonical locations | `Arsenicker Key, Jones Lagoon` |
| num_locations | integer | Distinct locations visited | `7` |
| total_images | integer | Images captured on this date | `320` |
| total_annotations | integer | Total bounding boxes | `410` |
| total_occupied | integer | Class 0 count | `355` |
| total_eggs | integer | Class 1 count | `20` |
| total_chicks | integer | Class 2 count | `30` |
| total_non_occupied | integer | Class 3 count | `5` |
| images_with_nests | integer | Images with >= 1 annotation | `265` |
| detection_rate | float (0-1) | images_with_nests / total_images | `0.828` |
| train_count | integer | Images in train split | `256` |
| test_count | integer | Images in test split | `32` |
| valid_count | integer | Images in valid split | `32` |

Season assignment: Dec-Feb = winter, Mar-May = spring, Jun-Aug = summer, Sep-Nov = fall.

---

## 5. location_reference.csv (Location Reference)

One row per canonical monitoring location (11 rows).

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| location_id | string | Canonical short code | `ArsenickerKey` |
| location_name | string | Full human-readable name | `Arsenicker Key` |
| raw_codes | string (pipe-separated) | All filename variants | `ARKE\|Arsenicker\|ArsenickerKey` |
| latitude | float | Approximate WGS 84 latitude | `25.490` |
| longitude | float | Approximate WGS 84 longitude | `-80.170` |
| description | string | Site description | `Mangrove island...` |
| total_images | integer | Total images from this location | `2012` |
| total_annotations | integer | Total annotations | `16581` |
| first_survey | date (ISO 8601) | Earliest survey date | `2010-01-14` |
| last_survey | date (ISO 8601) | Most recent survey date | `2024-10-16` |
| num_surveys | integer | Number of distinct flight dates | `100` |

**Note**: Coordinates are approximate. KRIS and PRIS locations need NPS confirmation.

---

## 6. Model Files

### Model Weights

| File | Description |
|------|-------------|
| `best.pt` | PyTorch model checkpoint with best validation performance |

### Model Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| architecture | YOLOv5s6 | Small variant with P6 layer (larger images) |
| image_size | 1920 | Input resolution in pixels (square) |
| epochs | 50 | Training passes |
| batch_size | 16 | Images per gradient update |
| optimizer | SGD | Stochastic Gradient Descent |

### Evaluation Metrics Files

| File | Description |
|------|-------------|
| `confusion_matrix.png` | True vs predicted class assignments |
| `F1_curve.png` | F1 score vs confidence threshold |
| `PR_curve.png` | Precision-Recall curve |
| `P_curve.png` | Precision vs confidence |
| `R_curve.png` | Recall vs confidence |
| `results.csv` | Per-epoch training metrics |
| `results.png` | Training curve visualization |
| `hyp.yaml` | Hyperparameters |
| `opt.yaml` | Training configuration |

### Results CSV Fields

| Column | Type | Description |
|--------|------|-------------|
| epoch | Integer | Training epoch number |
| train/box_loss | Float | Bounding box regression loss |
| train/obj_loss | Float | Objectness loss |
| train/cls_loss | Float | Classification loss |
| metrics/precision | Float | Validation precision |
| metrics/recall | Float | Validation recall |
| metrics/mAP_0.5 | Float | mAP at IoU=0.5 |
| metrics/mAP_0.5:0.95 | Float | mAP at IoU=0.5:0.95 |
| val/box_loss | Float | Validation box loss |
| val/obj_loss | Float | Validation objectness loss |
| val/cls_loss | Float | Validation classification loss |

---

## 7. Location Codes (Standardization Map)

35 raw filename codes mapped to 11 canonical locations:

| Canonical ID | Full Name | Raw Codes |
|-------------|-----------|-----------|
| ArsenickerKey | Arsenicker Key | ARKE, ARKE_, ArsenickeKeyr, Arsenicker, ArsenickerKey, ArsenickerKey copy, ArsenickerKeycopy |
| JonesLagoon | Jones Lagoon | JOLA, JonesLagoon, JonesLagoon_, JonesLagoon_ copy, JonesLagoon_coy |
| KeyBiscayne | Key Biscayne | KIBA, KIBA_copy, KIBA_jpg |
| KRIS | KRIS (Unidentified) | KRIS |
| MangroveKey | Mangrove Key | MAKE, MangroveKey |
| PRIS | PRIS (Unidentified) | PRIS |
| RaggedKey | Ragged Key | RAG3, RAG4, RaggedKey, RaggedKey5, RAKE, RAKE_ |
| SoldierKey | Soldier Key | SOKE, SOKE_, SOKE_ copy, SOKE_cocpy, SoldierKey, SoldierKey_ copy |
| WestArsenickerKey | West Arsenicker Key | WEAR, WEAR_cooy, WestArsenicker, WestArsenicker copy, WestArsenickerKey |
| DSC | DSC (Camera Prefix) | DSC |
| UNKNOWN | Unknown | Files with unparseable location fields |

---

## 8. Temporal Coverage

| Attribute | Value |
|-----------|-------|
| Earliest survey | January 14, 2010 |
| Latest survey | October 16, 2024 |
| Total unique flight dates | 117 |
| Survey frequency | Approximately monthly |
| Years represented | 2010, 2012-2024 (14 years) |
| Missing years | 2011 (not in dataset) |

---

## 9. Coordinate Reference

| Attribute | Value |
|-----------|-------|
| Study area | Biscayne National Park, Florida, USA |
| Approximate bounding box | 25.35N to 25.67N, -80.08W to -80.25W |
| Images | Not georeferenced (oblique aerial photographs) |
| Annotations | Pixel coordinates relative to each image |
