# Trained weights

Weights are too large for the git repository, so they are not stored here. Put these files in this folder to run the web app:

| File | What it is |
| --- | --- |
| `best.pt` | YOLOv5s muzzle detector |
| `triplet_aligned.pt` | ResNet50 triplet embedding model (128-d) |
| `triplet_results.csv` | Validation and test metrics, including the match threshold |
| `crops_aligned.zip` | Aligned muzzle crops used as the reference gallery |

Download them from the repository's Releases page, or retrain them with the notebook.
