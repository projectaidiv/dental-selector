"""توليد البيانات + أعمدة الموديل. Data generation + feature columns."""
import numpy as np
import pandas as pd

from engine import Case, evaluate, PRIORITY_KEYS
from knowledge_base import MATERIALS, REGIONS, RESTORATIONS

FLAGS = ["bruxism", "metal_allergy", "conservative", "discolored"]
FEATURES = (["rest_" + r for r in RESTORATIONS] + ["region_" + r for r in REGIONS]
            + PRIORITY_KEYS + FLAGS)


def case_to_row(case: Case) -> list:
    row = [1 if case.restoration == r else 0 for r in RESTORATIONS]
    row += [1 if case.region == r else 0 for r in REGIONS]
    row += [getattr(case, k) for k in PRIORITY_KEYS]
    row += [int(getattr(case, k)) for k in FLAGS]
    return row


PROFILES = {   # أنماط مرضى واقعية: كل نمط يحدد أولويات مميزة
    "budget":     dict(strength=2, esthetics=2, cost=5, biocompat=3, wear=2, longevity=2),
    "esthetic":   dict(strength=2, esthetics=5, cost=2, biocompat=3, wear=3, longevity=3),
    "durability": dict(strength=5, esthetics=2, cost=1, biocompat=3, wear=4, longevity=5),
    "balanced":   dict(strength=3, esthetics=3, cost=3, biocompat=3, wear=3, longevity=3),
    "health":     dict(strength=3, esthetics=3, cost=2, biocompat=5, wear=4, longevity=3),
}


def random_priorities(rng) -> dict:
    if rng.random() < 0.4:                       # عشوائي كامل
        return {k: int(rng.integers(1, 6)) for k in PRIORITY_KEYS}
    base = PROFILES[rng.choice(list(PROFILES))]  # نمط + تشويش بسيط
    return {k: int(np.clip(v + rng.integers(-1, 2), 1, 5)) for k, v in base.items()}


def random_case(rng) -> Case:
    return Case(
        restoration=rng.choice(RESTORATIONS), region=rng.choice(REGIONS),
        **random_priorities(rng),
        bruxism=bool(rng.random() < 0.25), metal_allergy=bool(rng.random() < 0.10),
        conservative=bool(rng.random() < 0.30), discolored=bool(rng.random() < 0.25),
    )


def generate_dataset(n=8000, seed=42, noise=0.03) -> pd.DataFrame:
    """كل حالة تتصنّف بأعلى مادة حسب قاعدة المعرفة + ضوضاء بسيطة (تمثّل اختلاف آراء الأطباء)."""
    rng = np.random.default_rng(seed)
    rows, labels = [], []
    for _ in range(n):
        case = random_case(rng)
        allowed = [r for r in evaluate(case) if r.allowed]
        if not allowed:
            continue
        noisy = [(r.score + rng.normal(0, noise), r.material) for r in allowed]
        labels.append(max(noisy)[1])
        rows.append(case_to_row(case))
    df = pd.DataFrame(rows, columns=FEATURES)
    df["label"] = labels
    return df


def build_model():
    from sklearn.ensemble import RandomForestClassifier
    return RandomForestClassifier(n_estimators=120, max_depth=14, min_samples_leaf=3,
                                  random_state=42, n_jobs=-1, class_weight="balanced_subsample")
