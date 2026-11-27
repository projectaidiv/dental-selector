"""قاعدة المعرفة: خواص المواد + دواعي الاستعمال (قيم تعليمية تقريبية).
Knowledge base: material properties + indications (approximate educational values).

كل خاصية من 1 (ضعيف) إلى 5 (ممتاز). الأرقام مبنية على المدى الشائع في مراجع
علوم المواد السنية وتحتاج مراجعة المشرف الأكاديمي قبل الاعتماد عليها.
Each property is scored 1 (poor) to 5 (excellent).
"""

MATERIALS = ["mono_zr", "layered_zr", "pfm", "emax", "feldspathic", "composite", "gold", "pmma"]

PROPERTIES = ["strength", "esthetics", "cost", "biocompat", "wear", "longevity", "conserve", "masking"]

# strength=قوة التحمل | esthetics=الجمال | cost=التوفير (5=رخيص) | biocompat=التوافق الحيوي
# wear=لطف المادة على الأسنان المقابلة | longevity=العمر الافتراضي
# conserve=الحفاظ على نسيج السن (أقل برد) | masking=إخفاء لون السن المتغير
SCORES = {
    "mono_zr":     dict(strength=5, esthetics=3, cost=2, biocompat=5, wear=3, longevity=5, conserve=4, masking=4),
    "layered_zr":  dict(strength=4, esthetics=4, cost=2, biocompat=5, wear=2, longevity=4, conserve=3, masking=5),
    "pfm":         dict(strength=4, esthetics=3, cost=4, biocompat=3, wear=2, longevity=4, conserve=2, masking=5),
    "emax":        dict(strength=3, esthetics=5, cost=3, biocompat=5, wear=4, longevity=4, conserve=4, masking=3),
    "feldspathic": dict(strength=1, esthetics=5, cost=2, biocompat=5, wear=3, longevity=3, conserve=5, masking=1),
    "composite":   dict(strength=2, esthetics=4, cost=5, biocompat=3, wear=4, longevity=2, conserve=5, masking=3),
    "gold":        dict(strength=5, esthetics=1, cost=1, biocompat=4, wear=5, longevity=5, conserve=5, masking=5),
    "pmma":        dict(strength=1, esthetics=3, cost=5, biocompat=2, wear=4, longevity=1, conserve=3, masking=2),
}

RESTORATIONS = ["crown", "veneer", "inlay_onlay", "bridge", "implant_crown", "temporary"]
REGIONS = ["anterior", "premolar", "molar"]

# مستوى الملاءمة: 2 = مناسبة | 1 = مناسبة بتحفّظ | 0 = غير مستخدمة لهذه التركيبة
INDICATION = {
    "crown":         dict(mono_zr=2, layered_zr=2, pfm=2, emax=2, feldspathic=0, composite=1, gold=2, pmma=0),
    "veneer":        dict(mono_zr=0, layered_zr=0, pfm=0, emax=2, feldspathic=2, composite=1, gold=0, pmma=0),
    "inlay_onlay":   dict(mono_zr=1, layered_zr=0, pfm=0, emax=2, feldspathic=1, composite=2, gold=2, pmma=0),
    "bridge":        dict(mono_zr=2, layered_zr=2, pfm=2, emax=1, feldspathic=0, composite=0, gold=2, pmma=0),
    "implant_crown": dict(mono_zr=2, layered_zr=2, pfm=2, emax=1, feldspathic=0, composite=0, gold=1, pmma=0),
    "temporary":     dict(mono_zr=0, layered_zr=0, pfm=0, emax=0, feldspathic=0, composite=1, gold=0, pmma=2),
}

# استثناءات حسب مكان السن: (تركيبة، منطقة، مادة) -> سبب بالعربي/إنجليزي
REGION_EXCLUSIONS = {
    ("bridge", "molar", "emax"): ("ضعيفة نسبيًا للجسور في منطقة الأضراس", "Too weak for posterior bridges"),
    ("bridge", "premolar", "emax"): ("غير مفضلة للجسور الخلفية الممتدة", "Not preferred for extended posterior bridges"),
    ("inlay_onlay", "molar", "feldspathic"): ("هشة جدًا لتحمل ضغط المضغ في الأضراس", "Too brittle for molar chewing load"),
    ("crown", "molar", "composite"): ("لا تتحمل أحمال الأضراس على المدى الطويل", "Cannot withstand molar loads long-term"),
    ("implant_crown", "molar", "emax"): ("غير مفضلة لتيجان الزرعات في الأضراس", "Not preferred for molar implant crowns"),
}

# عوامل تأثير مكان السن على الأوزان
LOAD = {"anterior": 1, "premolar": 2, "molar": 3}
ESTH_BOOST = {"anterior": 1.4, "premolar": 1.0, "molar": 0.6}

# معلومات المواد (عرض)
INFO = {
    "mono_zr": dict(
        name=("زركونيا مصمتة (Monolithic Zirconia)", "Monolithic Zirconia"),
        desc=("تاج من كتلة زركونيا واحدة بدون طبقة بورسلين، من أقوى المواد المتاحة.",
              "A single-block zirconia restoration with no veneering porcelain; one of the strongest options."),
        pros=(["قوة كسر عالية جدًا", "مناسبة لمرضى الصرير (Bruxism)", "توافق حيوي ممتاز", "تحتاج برد أقل من PFM"],
              ["Very high fracture strength", "Suitable for bruxism patients", "Excellent biocompatibility", "Needs less reduction than PFM"]),
        cons=(["الشفافية والجمال أقل من e.max", "الخشونة السطحية لو اتفقدت التلميع قد تبرد السن المقابل"],
              ["Less translucent than e.max", "May abrade opposing teeth if not well polished"]),
    ),
    "layered_zr": dict(
        name=("زركونيا مغطاة ببورسلين (Layered Zirconia)", "Layered Zirconia"),
        desc=("قلب زركونيا قوي مغطى بطبقة بورسلين لتحسين الشكل.",
              "A strong zirconia core covered with porcelain for better appearance."),
        pros=(["جمال أفضل من الزركونيا المصمتة", "إخفاء جيد للون السن المتغير", "توافق حيوي ممتاز"],
              ["Better esthetics than monolithic zirconia", "Good masking of dark teeth", "Excellent biocompatibility"]),
        cons=(["خطر تشقق/تقشر البورسلين (Chipping)", "تكلفة أعلى", "طبقة البورسلين أكثر تأثيرًا على الأسنان المقابلة"],
              ["Risk of porcelain chipping", "Higher cost", "Veneering porcelain is more abrasive to opposing teeth"]),
    ),
    "pfm": dict(
        name=("بورسلين على معدن (PFM)", "Porcelain-Fused-to-Metal (PFM)"),
        desc=("هيكل معدني مغطى بالبورسلين، تقنية تقليدية مجرّبة منذ عقود.",
              "A metal framework covered with porcelain; a long-established technique."),
        pros=(["قوة جيدة وتجربة سريرية طويلة", "تكلفة متوسطة", "يخفي اللون المتغير تمامًا"],
              ["Good strength with long clinical track record", "Moderate cost", "Fully masks discoloration"]),
        cons=(["يحتاج برد أكبر للسن", "خط معدني داكن عند اللثة", "لا يناسب مرضى حساسية المعادن"],
              ["Needs more tooth reduction", "Dark metal margin at the gum line", "Not for patients with metal allergy"]),
    ),
    "emax": dict(
        name=("ليثيوم ديسيليكات (IPS e.max)", "Lithium Disilicate (e.max)"),
        desc=("زجاج-سيراميك عالي الشفافية بقوة متوسطة، الاختيار الأشهر للجمال.",
              "A highly translucent glass-ceramic with medium strength; a top esthetic choice."),
        pros=(["جمال وشفافية ممتازان", "التصاق ممتاز بالسن (Bonding)", "لطيفة على الأسنان المقابلة", "تحتاج برد قليل"],
              ["Excellent esthetics and translucency", "Excellent bonding to tooth", "Gentle on opposing teeth", "Minimal reduction"]),
        cons=(["أقل قوة من الزركونيا", "لا تُفضّل للجسور الخلفية", "إخفاء اللون المتغير محدود"],
              ["Lower strength than zirconia", "Not preferred for posterior bridges", "Limited masking of dark substrate"]),
    ),
    "feldspathic": dict(
        name=("بورسلين فلسباري (Feldspathic Porcelain)", "Feldspathic Porcelain"),
        desc=("بورسلين تقليدي بأعلى مستوى جمال، لكنه هش ويُستعمل في الحالات الخفيفة.",
              "Classic porcelain with top-level esthetics, but brittle; used in low-stress cases."),
        pros=(["أفضل جمال طبيعي", "برد شبه معدوم في الفينير", "توافق حيوي ممتاز"],
              ["Best natural esthetics", "Almost no reduction for veneers", "Excellent biocompatibility"]),
        cons=(["هش ويحتاج التصاق قوي", "غير مناسب لمناطق الحمل العالي", "صعب في العمل والتكلفة مرتفعة"],
              ["Brittle and needs strong bonding", "Not for high-load areas", "Technique-sensitive and costly"]),
    ),
    "composite": dict(
        name=("كومبوزيت (Resin Composite)", "Resin Composite"),
        desc=("حشو راتنجي يمكن استعماله مباشرة أو كتركيبة غير مباشرة، اقتصادي وسهل الإصلاح.",
              "A resin-based material used directly or indirectly; economical and easy to repair."),
        pros=(["أقل تكلفة", "أسهل في الإصلاح", "محافظ جدًا على نسيج السن", "لطيف على الأسنان المقابلة"],
              ["Lowest cost", "Easy to repair", "Very conservative of tooth structure", "Gentle on opposing teeth"]),
        cons=(["قوة وعمر أقل", "قابل للتصبغ والتآكل", "لا يناسب الأحمال العالية"],
              ["Lower strength and lifespan", "Prone to staining and wear", "Not for high loads"]),
    ),
    "gold": dict(
        name=("سبائك الذهب / المعادن النفيسة (Gold Alloy)", "Gold / Noble Alloy"),
        desc=("المعيار التاريخي للمتانة والدقة، لكن شكله معدني وتكلفته عالية.",
              "The historical benchmark for durability and fit, but metallic in appearance and costly."),
        pros=(["متانة وعمر ممتازان", "لطيف جدًا على الأسنان المقابلة", "دقة إطباق عالية", "برد قليل"],
              ["Outstanding durability and lifespan", "Very gentle on opposing teeth", "Excellent marginal fit", "Minimal reduction"]),
        cons=(["شكل معدني غير جمالي", "تكلفة مرتفعة جدًا", "لا يناسب مرضى حساسية المعادن"],
              ["Metallic, non-esthetic look", "Very high cost", "Not for patients with metal allergy"]),
    ),
    "pmma": dict(
        name=("أكريليك مؤقت (PMMA)", "Provisional Acrylic (PMMA)"),
        desc=("مادة اقتصادية للتركيبات المؤقتة لحين تجهيز التركيبة النهائية.",
              "An economical material for provisional restorations until the final one is ready."),
        pros=(["رخيصة وسهلة التشكيل", "سهلة التعديل والإصلاح"],
              ["Cheap and easy to shape", "Easy to adjust and repair"]),
        cons=(["للاستعمال المؤقت فقط", "قوة وعمر قصير", "تصبغ مع الوقت"],
              ["Temporary use only", "Low strength and short lifespan", "Stains over time"]),
    ),
}
