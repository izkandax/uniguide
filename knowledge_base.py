"""UniGuide knowledge base: grade scale, career fields, personality traits and the
hand-curated profile (field + working-style traits) of every UiTM Diploma program.

The Syarat Am / Syarat Khas facts come from e-Panduan (data/uitm_diplomas.json);
this module holds the *domain knowledge* used by the soft-matching rules.
"""

# SPM grades, best -> worst. Index distance = number of "grade steps".
GRADE_ORDER = ["A+", "A", "A-", "B+", "B", "C+", "C", "D", "E", "G", "TH"]
GRADE_RANK = {g: i for i, g in enumerate(GRADE_ORDER)}
# Points used only for the approximate merit estimate (UPU-style 18-point scale).
GRADE_POINTS = {"A+": 18, "A": 16, "A-": 14, "B+": 12, "B": 10, "C+": 8, "C": 6,
                "D": 4, "E": 2, "G": 0, "TH": 0}

FIELDS = {
    "computing_data": "Computing, Data & Mathematics",
    "business_finance": "Business, Finance & Administration",
    "engineering_built": "Engineering & Built Environment",
    "health_applied_sci": "Health & Applied Sciences",
    "comm_media_design": "Communication, Media, Arts & Design",
    "hospitality_tourism": "Hospitality, Tourism, Culinary & Sports",
    "agri_food": "Agriculture, Plantation & Food Technology",
    "education_humanities": "Education, Languages & Islamic Studies",
}

TRAITS = {
    "analytical": "Analytical / problem-solver",
    "creative": "Creative / visual",
    "people": "People-oriented / service",
    "structured": "Structured / administrative",
    "hands_on": "Hands-on / technical",
}

# code: (primary field, [secondary fields], [traits])
PROGRAM_PROFILES = {
    "UE4143001": ("education_humanities", [], ["people", "creative"]),
    "UE4146001": ("education_humanities", [], ["people", "structured"]),
    "UE4211002": ("comm_media_design", [], ["creative", "hands_on"]),
    "UE4212001": ("comm_media_design", [], ["creative", "hands_on"]),
    "UE4212002": ("comm_media_design", [], ["creative", "people"]),
    "UE4212003": ("comm_media_design", ["business_finance"], ["creative", "structured", "people"]),
    "UE4212004": ("comm_media_design", [], ["creative", "hands_on"]),
    "UE4212005": ("comm_media_design", ["computing_data"], ["creative", "hands_on"]),
    "UE4213001": ("comm_media_design", ["computing_data"], ["creative", "hands_on"]),
    "UE4213002": ("comm_media_design", [], ["creative", "hands_on"]),
    "UE4213003": ("comm_media_design", ["computing_data"], ["creative", "analytical"]),
    "UE4213004": ("comm_media_design", [], ["creative", "hands_on"]),
    "UE4213005": ("comm_media_design", [], ["creative"]),
    "UE4213006": ("comm_media_design", ["engineering_built"], ["hands_on", "creative"]),
    "UE4214001": ("comm_media_design", ["engineering_built"], ["creative", "hands_on"]),
    "UE4214002": ("comm_media_design", [], ["creative", "hands_on"]),
    "UE4214003": ("comm_media_design", [], ["creative", "hands_on"]),
    "UE4214004": ("comm_media_design", ["engineering_built"], ["creative", "hands_on", "analytical"]),
    "UE4215001": ("comm_media_design", [], ["creative", "hands_on"]),
    "UE4215002": ("comm_media_design", [], ["creative", "hands_on"]),
    "UE4221001": ("business_finance", ["education_humanities", "agri_food"], ["structured", "analytical"]),
    "UE4222001": ("comm_media_design", [], ["creative"]),
    "UE4224001": ("comm_media_design", ["education_humanities"], ["people", "creative"]),
    "UE4321001": ("comm_media_design", [], ["people", "creative"]),
    "UE4322001": ("computing_data", ["business_finance"], ["structured", "analytical"]),
    "UE4322003": ("computing_data", ["education_humanities"], ["structured"]),
    "UE4340001": ("business_finance", [], ["people", "structured"]),
    "UE4340002": ("business_finance", [], ["structured", "people"]),
    "UE4343001": ("business_finance", ["computing_data"], ["analytical", "structured"]),
    "UE4343002": ("business_finance", [], ["analytical", "people"]),
    "UE4343003": ("business_finance", [], ["people", "analytical"]),
    "UE4343004": ("business_finance", ["computing_data"], ["analytical"]),
    "UE4343005": ("business_finance", ["education_humanities"], ["structured", "analytical"]),
    "UE4344001": ("business_finance", [], ["analytical", "structured"]),
    "UE4345001": ("business_finance", ["education_humanities"], ["structured", "people"]),
    "UE4345002": ("business_finance", [], ["structured", "people"]),
    "UE4346001": ("business_finance", ["computing_data"], ["structured"]),
    "UE4421001": ("health_applied_sci", [], ["analytical", "hands_on"]),
    "UE4422001": ("health_applied_sci", [], ["analytical", "hands_on"]),
    "UE4461001": ("computing_data", [], ["analytical"]),
    "UE4462001": ("computing_data", [], ["analytical"]),
    "UE4462002": ("computing_data", ["business_finance"], ["analytical"]),
    "UE4481001": ("computing_data", [], ["analytical", "hands_on"]),
    "UE4521001": ("engineering_built", [], ["analytical", "hands_on"]),
    "UE4522002": ("engineering_built", [], ["analytical", "hands_on"]),
    "UE4523001": ("engineering_built", ["computing_data"], ["analytical", "hands_on"]),
    "UE4524001": ("engineering_built", ["health_applied_sci"], ["analytical", "hands_on"]),
    "UE4524002": ("engineering_built", ["health_applied_sci"], ["hands_on", "analytical"]),
    "UE4526001": ("engineering_built", [], ["analytical", "hands_on"]),
    "UE4526002": ("engineering_built", ["business_finance"], ["analytical", "structured"]),
    "UE4526003": ("engineering_built", [], ["analytical", "hands_on"]),
    "UE4541001": ("agri_food", ["health_applied_sci"], ["analytical", "hands_on"]),
    "UE4542001": ("engineering_built", ["comm_media_design"], ["hands_on", "creative"]),
    "UE4543001": ("engineering_built", ["agri_food"], ["hands_on"]),
    "UE4545001": ("health_applied_sci", ["engineering_built"], ["analytical", "structured"]),
    "UE4545003": ("engineering_built", ["health_applied_sci"], ["analytical", "hands_on"]),
    "UE4545004": ("health_applied_sci", [], ["analytical"]),
    "UE4581001": ("engineering_built", ["comm_media_design"], ["creative", "hands_on"]),
    "UE4581002": ("engineering_built", ["business_finance"], ["people", "analytical"]),
    "UE4581003": ("engineering_built", [], ["analytical", "creative"]),
    "UE4581004": ("engineering_built", ["computing_data"], ["analytical", "hands_on"]),
    "UE4581005": ("computing_data", ["engineering_built"], ["analytical", "hands_on"]),
    "UE4582001": ("engineering_built", [], ["hands_on", "structured"]),
    "UE4620001": ("agri_food", [], ["hands_on"]),
    "UE4620002": ("agri_food", ["business_finance"], ["structured", "hands_on"]),
    "UE4620003": ("agri_food", ["health_applied_sci"], ["hands_on", "analytical"]),
    "UE4621001": ("agri_food", ["business_finance"], ["people", "hands_on"]),
    "UE4723001": ("health_applied_sci", [], ["people", "hands_on"]),
    "UE4724001": ("health_applied_sci", [], ["people", "hands_on"]),
    "UE4725001": ("health_applied_sci", [], ["analytical", "hands_on"]),
    "UE4725002": ("health_applied_sci", [], ["hands_on", "analytical"]),
    "UE4726001": ("health_applied_sci", [], ["people", "hands_on"]),
    "UE4726002": ("health_applied_sci", [], ["people", "hands_on"]),
    "UE4727001": ("health_applied_sci", [], ["analytical", "people"]),
    "UE4811001": ("hospitality_tourism", [], ["creative", "hands_on"]),
    "UE4811002": ("hospitality_tourism", [], ["people", "structured"]),
    "UE4811003": ("hospitality_tourism", [], ["creative", "hands_on"]),
    "UE4811004": ("hospitality_tourism", ["agri_food"], ["structured", "people"]),
    "UE4812001": ("hospitality_tourism", [], ["people"]),
    "UE4813001": ("hospitality_tourism", ["health_applied_sci"], ["hands_on", "people"]),
    "UE4813002": ("hospitality_tourism", ["business_finance"], ["people", "structured"]),
}

# Common SPM subjects shown in the UI even if no program names them explicitly.
COMMON_SUBJECTS = [
    "Bahasa Melayu", "Bahasa Inggeris", "Sejarah", "Matematik", "Pendidikan Islam",
    "Pendidikan Moral", "Matematik Tambahan", "Fizik", "Kimia", "Biologi", "Sains",
    "Sains Tambahan", "Sains Komputer", "Prinsip Perakaunan", "Ekonomi", "Perniagaan",
    "Pengajian Keusahawanan", "Geografi", "Pendidikan Seni Visual", "Grafik Komunikasi Teknikal",
    "Reka Cipta", "Sains Sukan", "Bahasa Arab", "Pendidikan Al-quran Dan Al-sunnah",
    "Pendidikan Syari'ah Islamiah", "Kesusasteraan Melayu Komunikatif", "Literature In English",
]

# ---- Official UPU merit formula (e-Panduan "Kalkulator Merit SPM", online.mohe.gov.my/epanduan/kalkulatorMerit/spm)
# Merit = ((Wajib/72*40 + Pakej/36*30 + Tambahan/36*10) / 80) * 90 + Ko-kurikulum
#   Wajib    : BM, BI, Matematik, Sejarah                      (40%)
#   Pakej    : 2 subjects allowed by the stream (STEM C: 1, /18) (30%)
#   Tambahan : best 2 other subjects                            (10%)
MERIT_UNIVERSAL = ["bahasa melayu", "bahasa inggeris", "matematik", "sejarah"]
_PA = ["biologi", "fizik", "kimia", "matematik tambahan"]
_PB = ["asas kelestarian", "grafik komunikasi teknikal", "lukisan kejuruteraan", "pengajian kejuruteraan awam",
       "pengajian kejuruteraan elektrik & elektronik", "pengajian kejuruteraan mekanikal", "pertanian", "reka cipta",
       "sains komputer", "sains rumah tangga", "sains sukan", "sains tambahan"]
_PC = ["akuakultur & haiwan rekreasi", "asuhan & pendidikan awal kanak-kanak", "gerontologi asas dan geriatrik",
       "hiasan dalaman", "katering dan penyajian", "kerja paip domestik", "kimpalan arka dan gas", "landskap dan nurseri",
       "menservis automobil", "menservis motosikal", "menservis peralatan elektrik domestik",
       "menservis peralatan penyejukan & penyamanan udara", "pembinaan domestik", "pembuatan perabot",
       "pemprosesan makanan", "pendawaian domestik", "penjagaan muka dan penggayaan rambut", "produksi multimedia",
       "produksi reka tanda", "reka bentuk grafik digital", "rekaan dan jahitan pakaian", "tanaman makanan"]
_KB = ["bahasa arab", "bahasa arab tinggi", "bahasa cina", "bahasa iban", "bahasa kadazandusun", "bahasa punjabi",
       "bahasa semai", "bahasa tamil", "bible knowledge"]
_KP = ["al-adab wa al-balaghah", "al-lughah al-arabiah al-mu'asirah", "al-syariah", "hifz al quran", "maharat al quran",
       "manahij al-'ulum al-islamiah", "pendidikan al-quran dan al-sunnah", "pendidikan syari'ah islamiah",
       "tasawwur islam", "turath al-quran dan al-sunnah", "turath bahasa arab", "turath dirasat islamiah", "usul al-din"]
_KS = ["alat muzik utama", "apresiasi tari", "aural dan teori muzik", "ekonomi", "geografi", "kesusasteraan cina",
       "kesusasteraan inggeris", "literature in english", "kesusasteraan melayu komunikatif", "kesusasteraan tamil",
       "koreografi tari", "lakonan", "lukisan", "multimedia kreatif", "muzik komputer", "pendidikan muzik",
       "pendidikan seni visual", "pengajian keusahawanan", "penulisan skrip", "perniagaan", "prinsip perakaunan",
       "produksi seni persembahan", "reka bentuk grafik", "reka bentuk industri", "reka bentuk kraf",
       "sejarah dan pengurusan seni", "seni halus 2d", "seni halus 3d", "sinografi", "tarian"]
# stream -> (label, subjects allowed as Pakej, how many Pakej subjects count)
MERIT_STREAMS = {
    "STEMA": ("STEM A", set(_PA), 2),
    "STEMB": ("STEM B", set(_PA + _PB), 2),
    "STEMC": ("STEM C", set(_PC + _PB), 1),
    "KSI": ("Kemanusiaan dan Sastera Ikhtisas", set(_KB + _KP + _KS), 2),
}
