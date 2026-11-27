"""محرك القواعد: يحسب ملاءمة كل مادة للحالة (0..1) مع الاستبعادات والتحذيرات.
Rule engine: scores each material for a case, with exclusions and cautions.
"""
from dataclasses import dataclass, field

from knowledge_base import (ESTH_BOOST, INDICATION, LOAD, MATERIALS, PROPERTIES,
                            REGION_EXCLUSIONS, SCORES)

PRIORITY_KEYS = ["strength", "esthetics", "cost", "biocompat", "wear", "longevity"]


@dataclass
class Case:
    restoration: str = "crown"
    region: str = "molar"
    strength: int = 3
    esthetics: int = 3
    cost: int = 3
    biocompat: int = 3
    wear: int = 3
    longevity: int = 3
    bruxism: bool = False
    metal_allergy: bool = False
    conservative: bool = False
    discolored: bool = False


@dataclass
class Result:
    material: str
    allowed: bool
    score: float = 0.0                       # ملاءمة مطلقة 0..1
    excluded_reason: tuple = ("", "")
    cautions: list = field(default_factory=list)   # [(key, ar, en)]
    top_props: list = field(default_factory=list)  # أهم خواص مناسبة لأولويات المستخدم


def weights(case: Case) -> dict:
    w = {k: float(getattr(case, k)) ** 2 for k in PRIORITY_KEYS}   # التربيع يبرز الأولويات القوية
    w["strength"] *= 0.7 + 0.3 * LOAD[case.region]
    w["esthetics"] *= ESTH_BOOST[case.region]
    if case.restoration == "veneer":
        w["strength"] *= 0.5          # الفينير لا يتحمل حمل مضغ مباشر
    if case.bruxism:
        w["strength"] *= 1.5
        w["longevity"] *= 1.3
        w["wear"] *= 1.3
    w["conserve"] = 16.0 if case.conservative else 3.0
    w["masking"] = 16.0 if case.discolored else 0.0
    return w


def evaluate_material(case: Case, m: str) -> Result:
    level = INDICATION[case.restoration][m]
    if level == 0:
        return Result(m, False, excluded_reason=(
            "غير مستخدمة عادةً لهذا النوع من التركيبات",
            "Not normally used for this restoration type"))
    key = (case.restoration, case.region, m)
    if key in REGION_EXCLUSIONS:
        return Result(m, False, excluded_reason=REGION_EXCLUSIONS[key])
    if case.metal_allergy and m in ("pfm", "gold"):
        return Result(m, False, excluded_reason=(
            "تحتوي على معادن، وغير مناسبة مع حساسية المعادن",
            "Contains metal; not suitable with metal allergy"))

    w = weights(case)
    total_w = sum(w.values())
    contrib = {p: w[p] * SCORES[m][p] for p in PROPERTIES}
    score = sum(contrib.values()) / (5.0 * total_w)

    cautions = []
    if level == 1:
        score *= 0.80
        cautions.append(("limited",
                         "مناسبة بتحفّظ لهذا النوع من التركيبات",
                         "Acceptable with limitations for this restoration type"))
    if case.restoration == "temporary" and m != "pmma":
        score *= 0.60
        cautions.append(("provisional",
                         "ليست مادة التركيبات المؤقتة المعتادة",
                         "Not the usual material for provisional restorations"))
    if case.bruxism and m in ("feldspathic", "emax", "pmma", "composite"):
        score *= 0.85
        cautions.append(("bruxism",
                         "قد لا تتحمل قوى الصرير (Bruxism)",
                         "May not withstand bruxism forces"))
    if case.bruxism and m == "layered_zr":
        score *= 0.92
        cautions.append(("chipping",
                         "خطر تقشّر البورسلين مع الصرير",
                         "Porcelain chipping risk with bruxism"))
    if case.discolored and m in ("emax", "feldspathic"):
        cautions.append(("masking",
                         "قدرة محدودة على إخفاء لون السن المتغير",
                         "Limited ability to mask a discolored tooth"))
    if case.region == "molar" and m == "feldspathic":
        cautions.append(("load",
                         "هشة نسبيًا في منطقة الأضراس",
                         "Relatively brittle in the molar region"))

    # أفضل خواص المادة مرتبة حسب وزنها عند المستخدم
    best = sorted(PROPERTIES, key=lambda p: contrib[p], reverse=True)
    top = [p for p in best if SCORES[m][p] >= 4 and w[p] > 0][:3]
    return Result(m, True, round(score, 4), cautions=cautions, top_props=top)


def evaluate(case: Case) -> list:
    """كل المواد (المسموح بها أولًا مرتبة بالدرجة ثم المستبعدة)."""
    res = [evaluate_material(case, m) for m in MATERIALS]
    allowed = sorted([r for r in res if r.allowed], key=lambda r: r.score, reverse=True)
    return allowed + [r for r in res if not r.allowed]
