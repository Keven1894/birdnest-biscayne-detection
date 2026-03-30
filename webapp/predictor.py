from __future__ import annotations

import json
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


def _is_unc_path(p: str) -> bool:
    # Support both \\server\share and //server/share
    return p.startswith("\\\\") or p.startswith("//")


def _copy_if_unc(src: Path, cache_dir: Path) -> Path:
    """
    Optionally copy a UNC-hosted model to a local cache to reduce network latency.
    If copying fails, fall back to the UNC path.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    dst = cache_dir / src.name
    try:
        if dst.exists() and dst.stat().st_size == src.stat().st_size:
            return dst
        shutil.copy2(src, dst)
        return dst
    except Exception:
        return src


@dataclass
class PredictionArtifact:
    labeled_relpath: str
    json_relpath: str
    summary: dict[str, Any]


class BirdNestPredictor:
    def __init__(self, model_path: str, conf: float = 0.25, imgsz: int = 1280) -> None:
        self.model_path = model_path
        self.conf = conf
        self.imgsz = imgsz

        mp = Path(model_path)
        if _is_unc_path(model_path):
            # Convert //server/share to \\server\share for Windows path handling if needed
            mp = Path(str(mp))

        cache_dir = Path(__file__).resolve().parent / "models_cache"
        local_path = _copy_if_unc(mp, cache_dir) if _is_unc_path(model_path) else mp
        self._effective_model_path = str(local_path)

        self.backend = "unknown"
        self.model = self._load_model()

    def _load_model(self):
        """
        Load model with best-effort compatibility.

        - If the weights are YOLOv8/Ultralytics-compatible, load with `ultralytics.YOLO`.
        - If the weights are YOLOv5-trained, fall back to YOLOv5 via torch.hub.
        """
        import sys
        
        # Pre-emptively add local yolov5 to sys.path to prevent import conflicts
        # This must be done BEFORE any ultralytics imports that might cache 'models' namespace
        default_yolov5_dir = str(Path(__file__).resolve().parent / "yolov5")
        yolov5_dir = os.environ.get("BIRDNEST_YOLOV5_DIR", default_yolov5_dir)
        yolov5_path = Path(yolov5_dir)
        if yolov5_path.exists() and str(yolov5_path) not in sys.path:
            sys.path.insert(0, str(yolov5_path))
        
        # Import here to keep module import cheap for tooling.
        try:
            from ultralytics import YOLO  # type: ignore
        except Exception:
            YOLO = None  # type: ignore

        if YOLO is not None:
            try:
                m = YOLO(self._effective_model_path)
                self.backend = "ultralytics"
                return m
            except Exception as e:
                # Many YOLOv5 checkpoints raise various compatibility errors in ultralytics.
                # Catch these and fall back to YOLOv5 loading.
                msg = str(e)
                is_yolov5_compat_error = (
                    "YOLOv5 model" in msg or 
                    "NOT forwards compatible" in msg or
                    "models.yolo" in msg or
                    "PosixPath" in msg or  # Linux-saved model on Windows
                    isinstance(e, (ModuleNotFoundError, NotImplementedError))
                )
                if not is_yolov5_compat_error:
                    # Unknown failure: re-raise.
                    raise

        # YOLOv5 fallback
        import torch

        # Verify YOLOv5 code directory exists (path already added to sys.path at function start)
        hubconf = yolov5_path / "hubconf.py"
        if not yolov5_path.exists() or not hubconf.exists():
            raise RuntimeError(
                "YOLOv5 weights detected, but a local YOLOv5 code directory was not found.\n"
                f"Tried BIRDNEST_YOLOV5_DIR={yolov5_dir}\n"
                "Fix:\n"
                "- Point BIRDNEST_YOLOV5_DIR to a YOLOv5 checkout that contains hubconf.py, OR\n"
                "- Copy yolov5 code to the webapp/yolov5 directory.\n"
            )

        # PyTorch 2.6+ defaults torch.load(weights_only=True), which breaks YOLOv5 checkpoint loading.
        # Since this model file is from a trusted internal source, we force weights_only=False during load.
        _orig_torch_load = torch.load

        def _torch_load_no_weights_only(*args, **kwargs):  # type: ignore
            if "weights_only" not in kwargs:
                kwargs["weights_only"] = False
            # Handle Linux-saved checkpoints on Windows: remap PosixPath → WindowsPath during unpickling.
            import pathlib
            _orig_posix = getattr(pathlib, "PosixPath", None)
            try:
                pathlib.PosixPath = pathlib.WindowsPath  # type: ignore
                return _orig_torch_load(*args, **kwargs)
            finally:
                if _orig_posix is not None:
                    pathlib.PosixPath = _orig_posix  # type: ignore

        torch.load = _torch_load_no_weights_only  # type: ignore
        try:
            m = torch.hub.load(str(yolov5_path), "custom", path=self._effective_model_path, source="local")
        finally:
            torch.load = _orig_torch_load  # type: ignore

        # Apply confidence threshold if supported (YOLOv5 models expose `conf` attribute)
        try:
            m.conf = float(self.conf)
        except Exception:
            pass
        self.backend = "yolov5"
        return m

    def predict_image(self, image_path: Path, results_dir: Path, base_name: str) -> PredictionArtifact:
        results_dir.mkdir(parents=True, exist_ok=True)

        if self.backend == "ultralytics":
            return self._predict_ultralytics(image_path, results_dir, base_name)
        if self.backend == "yolov5":
            return self._predict_yolov5(image_path, results_dir, base_name)
        raise RuntimeError(f"Unknown model backend: {self.backend}")

    def _predict_ultralytics(self, image_path: Path, results_dir: Path, base_name: str) -> PredictionArtifact:
        tmpdir = Path(tempfile.mkdtemp(prefix="birdnest_pred_"))
        try:
            preds = self.model.predict(
                source=str(image_path),
                conf=self.conf,
                imgsz=self.imgsz,
                save=False,
                verbose=False,
                project=str(tmpdir),
                name="pred",
                exist_ok=True,
            )
            if not preds:
                raise RuntimeError("No prediction result returned by model.")
            r0 = preds[0]

            names = getattr(self.model, "names", None) or getattr(r0, "names", None) or {}
            boxes = getattr(r0, "boxes", None)

            detections: list[dict[str, Any]] = []
            if boxes is not None and getattr(boxes, "xyxy", None) is not None:
                xyxy = boxes.xyxy.cpu().numpy()
                confs = boxes.conf.cpu().numpy() if getattr(boxes, "conf", None) is not None else None
                clses = boxes.cls.cpu().numpy() if getattr(boxes, "cls", None) is not None else None

                for i in range(len(xyxy)):
                    cls_id = int(clses[i]) if clses is not None else None
                    detections.append(
                        {
                            "class_id": cls_id,
                            "class_name": names.get(cls_id, str(cls_id)) if cls_id is not None else None,
                            "confidence": float(confs[i]) if confs is not None else None,
                            "box_xyxy": [float(x) for x in xyxy[i].tolist()],
                        }
                    )

            plotted = r0.plot()
            if not isinstance(plotted, np.ndarray):
                raise RuntimeError("Unexpected plot() result type.")
            plotted_rgb = plotted[:, :, ::-1] if plotted.ndim == 3 and plotted.shape[2] == 3 else plotted

            out_img = results_dir / f"{base_name}.jpg"
            Image.fromarray(plotted_rgb).save(out_img, quality=92)

            out_json = results_dir / f"{base_name}.json"
            payload = {
                "backend": self.backend,
                "model_path": self.model_path,
                "effective_model_path": self._effective_model_path,
                "conf": self.conf,
                "imgsz": self.imgsz,
                "image_filename": image_path.name,
                "detections": detections,
                "num_detections": len(detections),
            }
            out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")

            return PredictionArtifact(
                labeled_relpath=f"results/{out_img.name}",
                json_relpath=f"results/{out_json.name}",
                summary={"num_detections": len(detections)},
            )
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def _predict_yolov5(self, image_path: Path, results_dir: Path, base_name: str) -> PredictionArtifact:
        # YOLOv5 torch.hub results object supports .render() and .pandas().xyxy[0]
        results = self.model(str(image_path), size=int(self.imgsz))

        # Build detections
        names = getattr(self.model, "names", {}) or {}
        det_rows: list[dict[str, Any]] = []
        try:
            df = results.pandas().xyxy[0]
            for _, row in df.iterrows():
                cls_id = int(row.get("class")) if "class" in row else None
                det_rows.append(
                    {
                        "class_id": cls_id,
                        "class_name": names.get(cls_id, str(cls_id)) if cls_id is not None else row.get("name"),
                        "confidence": float(row.get("confidence")) if "confidence" in row else None,
                        "box_xyxy": [float(row.get("xmin")), float(row.get("ymin")), float(row.get("xmax")), float(row.get("ymax"))],
                    }
                )
        except Exception:
            # Fallback: empty detections if parsing fails
            det_rows = []

        # Render labeled image in-memory (avoid writing to runs/)
        results.render()
        if not getattr(results, "ims", None):
            raise RuntimeError("YOLOv5 results did not contain rendered images.")
        img0 = results.ims[0]  # numpy array, typically BGR
        if not isinstance(img0, np.ndarray):
            raise RuntimeError("Unexpected YOLOv5 rendered image type.")
        img_rgb = img0[:, :, ::-1] if img0.ndim == 3 and img0.shape[2] == 3 else img0

        out_img = results_dir / f"{base_name}.jpg"
        Image.fromarray(img_rgb).save(out_img, quality=92)

        out_json = results_dir / f"{base_name}.json"
        payload = {
            "backend": self.backend,
            "model_path": self.model_path,
            "effective_model_path": self._effective_model_path,
            "conf": self.conf,
            "imgsz": self.imgsz,
            "image_filename": image_path.name,
            "detections": det_rows,
            "num_detections": len(det_rows),
        }
        out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        return PredictionArtifact(
            labeled_relpath=f"results/{out_img.name}",
            json_relpath=f"results/{out_json.name}",
            summary={"num_detections": len(det_rows)},
        )


