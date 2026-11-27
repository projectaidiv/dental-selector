"""الدمج بين القواعد والموديل (Hybrid). Hybrid = rules + ML."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from engine import Case, evaluate
from ml_core import FEATURES, build_model, case_to_row, generate_dataset

BASE = Path(__file__).parent
MODEL_PATH = BASE / "model" / "dental_model.joblib"
META_PATH = BASE / "model" / "model_meta.json"

RULE_WEIGHT, ML_WEIGHT = 0.7, 0.3


def load_meta() -> dict:
    try:
        return json.loads(META_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def load_model():
    """يحمّل الموديل المحفوظ؛ ولو فشل (اختلاف إصدار المكتبة مثلًا) يدرّب نسخة جديدة في ثوانٍ.
    Loads the saved model; if that fails (e.g. library version mismatch) it retrains in seconds."""
    try:
        import joblib
        model = joblib.load(MODEL_PATH)
        model.predict_proba(pd.DataFrame(np.zeros((1, len(FEATURES))), columns=FEATURES))   # اختبار سريع
        return model, "saved"
    except Exception:
        try:
            df = generate_dataset(n=6000, seed=42)
            return build_model().fit(df[FEATURES], df["label"]), "retrained"
        except Exception:
            return None, "none"


def recommend(case: Case, model=None) -> list:
    """يرجع قائمة مرتبة: كل عنصر قاموس فيه المادة والدرجات والتحذيرات."""
    results = evaluate(case)
    allowed = [r for r in results if r.allowed]
    ml = {}
    if model is not None and allowed:
        proba = model.predict_proba(pd.DataFrame([case_to_row(case)], columns=FEATURES))[0]
        ml = dict(zip(model.classes_, proba))
    max_rule = max((r.score for r in allowed), default=1.0) or 1.0
    max_ml = max((ml.get(r.material, 0.0) for r in allowed), default=0.0)
    out = []
    for r in results:
        if not r.allowed:
            out.append(dict(material=r.material, allowed=False, reason=r.excluded_reason))
            continue
        p = float(ml.get(r.material, 0.0))
        rule_rel = r.score / max_rule
        ml_rel = (p / max_ml) if max_ml > 0 else rule_rel
        final = (RULE_WEIGHT * rule_rel + ML_WEIGHT * ml_rel) if ml else rule_rel
        out.append(dict(material=r.material, allowed=True, rule_score=r.score, ml_prob=p,
                        final=final, cautions=r.cautions, top_props=r.top_props))
    allowed_out = sorted([o for o in out if o["allowed"]], key=lambda o: o["final"], reverse=True)
    if allowed_out and ml:
        ml_top = max(allowed_out, key=lambda o: o["ml_prob"])["material"]
        for o in allowed_out:
            o["ml_agrees"] = (o["material"] == ml_top)
    return allowed_out + [o for o in out if not o["allowed"]]
