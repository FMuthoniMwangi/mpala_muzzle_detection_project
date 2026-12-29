# MPALA: Cattle Identification from Muzzle Images

**Muzzle Pattern Analysis and Livestock Authentication.** A deep learning pipeline that finds a cow's muzzle in a photo, enhances the ridge pattern, and identifies the animal, including animals the model has never seen.

Built by **Faith Mwangi** and **Yahya Mohammed** (USIU-Africa) for a Deep Learning for Computer Vision term project.'

Project Presentation

View the MPALA Project Application Demonstration

A web-based livestock management application that brings biometric cattle identification and farm record management together.

## Why this project matters

Ear tags and branding can injure cattle and can be lost or tampered with. A cow's muzzle has a unique pattern of beads and ridges, like a human fingerprint, so a photo can identify the animal without touching it.

Built with React (Vite), FastAPI and PostgreSQL, the application includes:

### Application Demonstration

[View the MPALA Application Demonstration](https://canva.link/14kbbb4ahfbazjr)

The application provides:

### Completed Features
- **Dashboard:** Overview of registered cattle and muzzle image records.
- **Cattle Identification:** Upload muzzle photographs and view biometric matching results.
- **Animal Registry:** Register cattle, manage profiles and upload muzzle photographs.

### Features In Progress
- **Health Records:** Development of vaccination, treatment and veterinary visit management.
- **Ownership Transfers:** Development of cattle ownership transfer workflows.
- **Notifications:** Development of system notification management.
- **Settings:** Further development of application settings and account configuration.


## Headline results

| Task | Result |
| --- | --- |
| Muzzle detection on unseen animals (YOLOv5s, 616 test images) | 98.7% of muzzles found, precision 0.948, recall 0.935, mAP50 0.951 |
| Identifying known animals (Wide ResNet50, 677 test photos, 242 animals) | **95.0% accuracy**, macro F1 0.951, 95% CI 93.2 to 96.6 |
| Identifying unseen animals (triplet embeddings, 37 new animals) | Rank-1 **73.4%**, verification AUC **0.922**, EER 15.4% |
| Speed per image on GPU (RTX 3090) | 4.3 ms triplet model, 10.5 ms detector |

## Pipeline

```mermaid
flowchart LR
    A[Photo] --> B[YOLOv5s<br/>find muzzle]
    B --> C[Level using nostrils<br/>crop 300 x 300]
    C --> D[CLAHE + unsharp mask]
    D --> E[Classifier<br/>known animals]
    D --> F[Triplet embedding 128-d<br/>unseen animals]
```

1. **Detection.** YOLOv5s localises the muzzle.
2. **Preprocessing.** The crop is levelled using the nostrils, then CLAHE (clip 2.0, 8 x 8 tiles) and an unsharp mask (amount 0.5) bring out the ridges.
3. **Known animals.** ResNet50, VGG16_BN and Wide ResNet50 classifiers, with a weighted-loss and augmentation ablation.
4. **Unseen animals.** ResNet50 with a 128-d embedding trained with batch-hard triplet loss (margin 0.3). Animals are matched by distance, so new cattle can be enrolled without retraining.

![Enhancement steps](figures/preprocessing_steps.jpg)

## Data

Muzzle photos annotated on Roboflow: 4,994 images, of which 4,431 from 242 animals were used (558 had no muzzle box, 2 animals had too few photos). The images are not included in this repository.

- **YOLO and triplet model:** split by animal (169 / 36 / 37 animals for train / validation / test), so test animals are never seen in training.
- **Classifiers:** can only predict animals they have seen, so each animal's photos are split across train, validation and test, keeping near-identical burst shots together.

![Data split](figures/data_split.png)

## Results in detail

### Known animals

| Model | Test accuracy |
| --- | --- |
| Wide ResNet50 + weighted loss + augmentation | **95.0%** |
| ResNet50 + weighted loss + augmentation | 93.9% |
| ResNet50 + augmentation | 93.8% |
| ResNet50, raw (unaligned) crops | 91.6% |
| ResNet50 baseline | 90.8% |
| ResNet50 + weighted loss | 88.9% |
| VGG16_BN baseline | 85.5% |

Augmentation was the main gain (90.8% to 93.8%, p = 0.001). Weighted loss alone lowered accuracy (p = 0.035), and alignment and enhancement gave no significant gain (raw vs aligned, p = 0.51). Animals with the fewest photos improved from 88.7% to 93.8% with weighted loss and augmentation. Full numbers are in [`results/`](results/).

![Classifier comparison](figures/classifier_comparison.png)

### Unseen animals

On 37 animals never seen in training, the triplet model reaches rank-1 73.4% and AUC 0.922. At the validation threshold (0.81), 85.6% of same-animal pairs are accepted and 16.6% of different-animal pairs are wrongly accepted. Triplet training raised the t-SNE silhouette score from 0.049 to 0.208.

![t-SNE before and after](figures/tsne_before_after_triplet.jpg)
![Retrieval examples](figures/retrieval_examples.jpg)

### Robustness and speed

Compressing the crops as JPEG hurts both models. The known-animal classifier holds at quality 100 (95.1%) but falls to 90.4% at quality 75, 82.1% at 50 and 65.1% at 25. The triplet model is more sensitive: rank-1 drops from 73.4% to 52.7% at quality 75 and 45.5% at quality 50. Crops should be stored at high quality.

| Model | CPU (ms) | GPU (ms) |
| --- | --- | --- |
| YOLOv5s detector | 96.7 | 10.5 |
| Triplet ResNet50 | 116.7 | 4.3 |
| Wide ResNet50 classifier | 452.2 (unstable) | 4.4 |

![JPEG robustness](figures/jpeg_robustness.png)

## Limitations

- The detector was stopped at epoch 19 of 50 to save GPU time. Validation mAP50 was already about 0.99.
- Classifiers are split within animals while the detector and triplet model are split by animal, so the two accuracy figures are not directly comparable.
- Nostril-based alignment is a heuristic and can fail on side views.
- JPEG compression was applied to processed crops, not original photos.
- About 1 in 6 different-animal pairs from unseen cattle were wrongly accepted. This is a research prototype, not a production identification system.

## Repository structure

```
notebooks/   Full pipeline: data, EDA, splits, preprocessing, YOLO, classifiers, triplet, robustness, latency, t-SNE
src/         Preprocessing module (alignment, cropping, CLAHE, unsharp mask, data loading)
app/         Streamlit website: identify, verify and register animals from a photo
results/     Metrics as CSV (ablation, significance, confidence intervals, JPEG, latency, per-animal)
figures/     Graphs used in the report and poster
docs/        Poster (PDF)
models/      Where trained weights go (see models/README.md)
```

## Run it

**Notebook.** Open `notebooks/mpala_muzzle_pipeline.ipynb` in Google Colab with a GPU. Add your Roboflow key as a Colab secret named `ROBOFLOW_API_KEY`. Never paste the key into the notebook.

**Web app.**

```bash
git clone https://github.com/FMuthoniMwangi/mpala_muzzle_detection_project
cd mpala_muzzle_detection_project
pip install -r requirements.txt
git clone https://github.com/ultralytics/yolov5
pip install -r yolov5/requirements.txt
# put the trained weights in models/ (see models/README.md)
python -m streamlit run app/app.py
```

## Tech

Python, PyTorch, torchvision, YOLOv5, OpenCV, scikit-learn, pandas, Streamlit, Plotly, Roboflow.

## Authors

- **Faith Mwangi**
- **Yahya Mohammed**

## License

MIT. See [LICENSE](LICENSE). The dataset is not included and remains with its owners.
