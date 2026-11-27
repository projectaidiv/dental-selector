"""اختبارات حالات سريرية نموذجية: تأكد إن النظام الهجين يعطي نتائج منطقية.
Clinical sanity checks. Run:  python tests/test_scenarios.py   (or pytest)
الحالات "المتوقعة" معتمدة على المبادئ الشائعة في مراجع المواد السنية، ويراجعها المشرف.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine import Case
from predictor import load_model, recommend

# (الوصف، الحالة، مواد مقبولة كأفضل اختيار، مواد ممنوع ظهورها في المراكز الثلاثة الأولى)
SCENARIOS = [
    ("molar crown + bruxism + high strength", Case("crown", "molar", strength=5, longevity=5, bruxism=True),
     {"mono_zr", "gold"}, {"feldspathic", "emax", "pmma"}),
    ("anterior veneer, maximum esthetics", Case("veneer", "anterior", esthetics=5, strength=2),
     {"emax", "feldspathic"}, {"gold", "pfm", "mono_zr"}),
    ("temporary crown", Case("temporary", "premolar", cost=5), {"pmma"}, {"gold", "emax"}),
    ("posterior bridge, strength first", Case("bridge", "molar", strength=5),
     {"mono_zr", "gold", "layered_zr", "pfm"}, {"feldspathic", "composite", "pmma", "emax"}),
    ("metal allergy molar crown", Case("crown", "molar", metal_allergy=True, strength=4),
     {"mono_zr", "emax", "layered_zr"}, {"pfm", "gold"}),
    ("budget inlay premolar", Case("inlay_onlay", "premolar", cost=5, strength=2, esthetics=2),
     {"composite"}, {"pmma"}),
    ("anterior crown, esthetics + discolored tooth", Case("crown", "anterior", esthetics=5, discolored=True),
     {"layered_zr", "emax", "mono_zr"}, {"pmma", "feldspathic"}),
    ("molar gold-friendly: durability + wear friendly, esthetics ignored",
     Case("inlay_onlay", "molar", esthetics=1, strength=5, longevity=5, wear=5, cost=1),
     {"gold"}, {"pmma", "feldspathic"}),
    ("implant crown molar", Case("implant_crown", "molar", strength=5), {"mono_zr", "layered_zr", "pfm"},
     {"emax", "feldspathic", "composite", "pmma"}),
]


def run():
    model, _ = load_model()
    failed = 0
    for name, case, ok_top, banned in SCENARIOS:
        res = [r for r in recommend(case, model) if r["allowed"]]
        top1 = res[0]["material"]
        top3 = {r["material"] for r in res[:3]}
        good = top1 in ok_top and not (top3 & banned)
        failed += (not good)
        print(("PASS" if good else "FAIL"), "|", name, "->", [r["material"] for r in res[:3]])
    print(f"\n{len(SCENARIOS) - failed}/{len(SCENARIOS)} scenarios passed")
    return failed


def test_scenarios():
    assert run() == 0


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
