# Open Fire Image Datasets (Web Sources)

Use open/public datasets to build a larger training set without scraping copyrighted random images.

## Recommended sources

- Kaggle: Fire and Smoke Detection datasets (YOLO format or convertible)
- Roboflow Universe: Fire/Smoke object detection datasets
- AIDER datasets and university open fire datasets

Before use, verify each dataset license allows your intended usage.

## Build one merged dataset

Put each source in a folder containing:

- `images/`
- `labels/`

Then merge/split:

```bash
cd training
python prepare_fire_dataset.py \
  --sources /path/dataset_a /path/dataset_b /path/dataset_c \
  --output /path/fire_merged_dataset \
  --val-ratio 0.15 \
  --test-ratio 0.10
```

Update `data.yaml`:

```yaml
path: /path/fire_merged_dataset
train: images/train
val: images/val
test: images/test
names:
  0: fire
  1: smoke
```

Then train with `train_fire_model.py`.

## Accuracy tips

- Include hard negatives: sunsets, car headlights, street lights, fog
- Keep class labels consistent across datasets
- Remove blurry/incorrect labels before training
- Retrain with new false-positive samples from production logs
