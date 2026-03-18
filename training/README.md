# Fire Model Training Guide

This folder helps you train a more accurate fire/smoke detector using thousands of labeled images.

## 1. Prepare a large labeled dataset

Use YOLO detection format:

- `images/train`, `images/val`, `images/test`
- `labels/train`, `labels/val`, `labels/test`
- Each label file contains: `class x_center y_center width height` (normalized 0 to 1)

Recommended dataset size for better accuracy:

- 5,000 to 20,000+ images total
- Balanced classes (`fire` and `smoke`)
- Include hard negatives (sunset, lights, fog, dust) to reduce false alarms
- Include day/night, indoor/outdoor, long-distance and close-up shots

## 2. Configure dataset yaml

```bash
cd training
cp data.yaml.example data.yaml
```

Edit `data.yaml` and set the correct dataset path.

If you have multiple web datasets, merge them first:

```bash
cd training
python prepare_fire_dataset.py \
  --sources /path/dataset_a /path/dataset_b /path/dataset_c \
  --output /path/fire_merged_dataset \
  --val-ratio 0.15 \
  --test-ratio 0.10
```

Then set `path: /path/fire_merged_dataset` in `data.yaml`.

## 3. Install training dependencies

If not already installed:

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

## 4. Train with strong baseline settings

```bash
cd training
python train_fire_model.py \
  --data data.yaml \
  --model yolov8m.pt \
  --epochs 150 \
  --imgsz 640 \
  --batch 16 \
  --name fire_detector_v1
```

Tips:

- Use `yolov8l.pt` if you have enough GPU memory for even better accuracy.
- Increase epochs to 200 to 300 for very large datasets.
- Keep validation set clean and representative.

## 5. Use the trained model in backend

After training, set your best checkpoint in `backend/.env`:

```env
MODEL_NAME=../training/runs/fire_detector_v1/weights/best.pt
CONFIDENCE_THRESHOLD=0.35
```

Then restart backend:

```bash
cd backend
source venv/bin/activate
python main.py
```

## 6. Accuracy checklist

- Verify `mAP50` and `mAP50-95` on validation and test sets
- Check precision/recall tradeoff at different confidence thresholds
- Evaluate false positives on non-fire scenes
- Retrain periodically with newly collected real-world samples

Additional resource: `training/WEB_DATASETS.md`
