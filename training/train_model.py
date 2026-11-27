"""تدريب الموديل وتقييمه وحفظه:  python training/train_model.py
Train, evaluate and save the model. Runs in ~30 seconds on CPU (no GPU needed).
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import sklearn
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, classification_report,
                             confusion_matrix)
from sklearn.model_selection import train_test_split

from ml_core import FEATURES, build_model, generate_dataset
from knowledge_base import MATERIALS

OUT = ROOT / "model"
OUT.mkdir(exist_ok=True)

df = generate_dataset(n=8000, seed=42)
X, y = df[FEATURES], df["label"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

model = build_model().fit(X_tr, y_tr)
pred = model.predict(X_te)
acc = accuracy_score(y_te, pred)
proba = model.predict_proba(X_te)
top3 = np.mean([y_te.iloc[i] in model.classes_[np.argsort(proba[i])[::-1][:3]] for i in range(len(y_te))])
report = classification_report(y_te, pred, output_dict=True, zero_division=0)
print(f"Samples: {len(df)} | Test accuracy: {acc*100:.2f}% | Top-3 accuracy: {top3*100:.2f}%")
print(classification_report(y_te, pred, zero_division=0))

labels = [m for m in MATERIALS if m in set(y_te)]
fig, ax = plt.subplots(figsize=(7, 7))
ConfusionMatrixDisplay(confusion_matrix(y_te, pred, labels=labels), display_labels=labels).plot(
    ax=ax, cmap="GnBu", colorbar=False, xticks_rotation=45)
plt.tight_layout(); plt.savefig(OUT / "confusion_matrix.png", dpi=140); plt.close()

imp = sorted(zip(FEATURES, model.feature_importances_), key=lambda t: t[1])
fig, ax = plt.subplots(figsize=(7, 6))
ax.barh([k for k, _ in imp], [v for _, v in imp], color="#0E8F8A")
ax.set_title("Feature importance"); plt.tight_layout()
plt.savefig(OUT / "feature_importance.png", dpi=140); plt.close()

joblib.dump(model, OUT / "dental_model.joblib", compress=5)
meta = {
    "trained_on": str(date.today()), "n_samples": int(len(df)),
    "test_accuracy": float(acc), "top3_accuracy": float(top3),
    "algorithm": "RandomForestClassifier", "scikit_learn_version": sklearn.__version__,
    "features": FEATURES, "classes": list(model.classes_),
    "per_class_f1": {k: round(v["f1-score"], 3) for k, v in report.items() if k in set(y_te)},
    "feature_importance": {k: round(float(v), 4) for k, v in imp[::-1]},
}
(OUT / "model_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print("Saved model to", OUT)
