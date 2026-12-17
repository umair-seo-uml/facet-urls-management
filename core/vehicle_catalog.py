"""Curated vehicle catalogue for make-dependent model selection.

Model names retain source display casing. Duplicate source rows are retained in
SOURCE_MODEL_ROWS; selectors show unique names within each make.
"""
MAKES = [
    "ACURA", "Alfa Romeo", "Audi", "BENTLEY", "BMW", "BUICK", "BYD",
    "CHANGAN", "Chery", "Chevrolet", "CITROEN", "Daihatsu", "Dodge", "FAW",
    "Ferrari", "Fiat", "Ford", "GEELY", "GMC", "Haval", "Hino", "Honda",
    "HOWO", "Hummer", "Hyundai", "Isuzu", "JAGUAR", "JEEP", "Jetour", "KIA",
    "Land Rover", "Lexus", "Mahindra", "Mazda", "Mercedes-Benz", "MG",
    "Mitsubishi", "Mitsubishi Fuso", "Nissan", "OTHER ALL", "PEUGEOT",
    "Pontiac", "Porsche", "RENAULT", "Rolls Royce", "Shanghai Shenlong",
    "SKODA", "SSANGYONG", "Subaru", "Suzuki", "Tesla", "Toyota",
    "Volkswagen", "VOLVO", "YUTONG",
]

# Model-to-make associations inferred from manufacturer/model knowledge.
# Uncertain commercial/generic labels are intentionally kept in REVIEW_MODELS.
MODEL_MAP = {
    "ACURA": ["MDX", "RDX", "TL", "TSX", "ZDX"],
    "Alfa Romeo": ["Giulietta"],
    "Audi": ["A1", "A3", "A4", "A5", "A6", "A7", "A8L TFSI QU", "Q2", "Q3", "Q5", "Q7", "Q8", "S3", "S4", "TT ROADSTER"],
    "BENTLEY": ["Continental"],
    "BMW": ["1 SERIES", "2 SERIES", "3 Series", "4 SERIES", "5 SERIES", "6 SERIES", "7 SERIES", "M3 COUPE", "X1", "X2", "X3", "X4", "X5", "X6"],
    "BUICK": ["BUICK OTHERS", "BREEZE", "ENCLAVE", "EXCELLE", "GL8"],
    "BYD": ["Dolphin", "Han", "Qin", "Qin PLUS", "Seagull", "Seal", "Seal 05", "Seal 06", "Seal 07", "Seal 08", "Sealion 05", "Sealion 06", "Sealion 07", "Song", "Song PLUS", "Song Pro", "Song Ultra", "Tang", "Yuan PLUS", "Yuan Pro", "Yuan UP"],
    "CHANGAN": ["CS76", "e-Mighty", "OSHAN X5", "OSHAN X5 PLUS", "OSHAN X7", "OSHAN X7 PLUS", "OSHAN Z6"],
    "Chery": ["Arrizo 5", "Arrizo 5 GT", "Arrizo 5 PLUS", "Arrizo 8", "Explore 06", "Explore 06 C", "Tiggo 3X", "Tiggo 5x", "Tiggo 7", "Tiggo 7 C", "Tiggo 7 PLUS", "Tiggo 8", "Tiggo 8 PLUS", "Tiggo 8 PRO", "Tiggo 9", "Tiggo 9 C"],
    "Chevrolet": ["Camaro", "CAVALIER", "COLORADO", "Corvette", "cruze", "Equinox", "Malibu", "SILVERADO", "SPARK", "TRAILBLAZER", "Trax"],
    "CITROEN": ["CITROEN OTHERS", "SpaceTourer M", "SpaceTourer XL"],
    "Daihatsu": ["BEGO", "CAST", "COPEN", "DUET", "Mira", "MOVE", "TANTO", "TERIOS", "TERIOS KID"],
    "Dodge": ["CHALLENGER", "Journey", "RAM"],
    "FAW": ["FAW OTHERS", "J6", "Jiefang"],
    "Ferrari": [],
    "Fiat": ["500", "Panda"],
    "Ford": ["C-MAX", "Econoline", "ESCORT", "EVEREST", "Explorer", "F-150", "FIESTA", "FOCUS", "KUGA", "MONDEO", "MUSTANG", "RANGER", "Ranger Raptor", "S-MAX", "TAURUS"],
    "GEELY": ["ATLAS", "Galaxy 8", "Galaxy A7", "Galaxy E5", "Galaxy E8", "Galaxy Geome", "Galaxy L6", "Galaxy L7", "Galaxy M7", "Galaxy M9", "Galaxy Stellar 6", "Galaxy Xingjian 7", "Monjaro"],
    "GMC": ["G Series", "YUKON"],
    "Haval": ["H2", "H3", "H6"],
    "Hino": ["155 DC CAB-OVER", "195 DC CAB-OVER", "195h HYBRID CAB-OVER", "195hDC HYBRID CAB-OVER", "238 CONVENTIONAL", "258ALP CONVENTIONAL", "258LP CONVENTIONAL", "268 CONVENTIONAL", "268A CONVENTIONAL", "338 CONVENTIONAL", "Dutro", "HINO OTHERS", "Liesse", "Liesse II", "Ranger", "700 Series"],
    "Honda": ["ACCORD", "ACCORD 2.4", "ACCORD 3.5", "AVANCIER", "BR-V", "Civic", "CIVIC TYPE R", "CR-V", "FIT", "Freed", "HR-V", "Insight", "Inspire", "Integra", "JADE", "Jazz", "Odyssey", "PILOT", "STEPWAGON", "Stream", "VEZEL", "XR-V"],
    "HOWO": ["HOWO OTHERS", "K 6x4 Tractor Head (2023)", "T7H"],
    "Hummer": ["H2", "H3"],
    "Hyundai": ["Accent", "Elantra", "GENESIS", "GRAND STAREX", "I30", "I40", "IONIQ", "KONA", "PALISADE", "SANTA-FE", "SONATA", "SONATA DN8", "SONATA NEW RISE", "Tucson", "Tuscon", "VERNA", "VELOSTER"],
    "Isuzu": ["D-MAX", "ELF TRUCK", "FVR", "Forward", "GIGA", "JUSTON", "N Series", "NPR", "NQR"],
    "JAGUAR": ["F-PACE", "XF", "XJ SERIES"],
    "JEEP": ["Cherokee", "Compass", "Gladiator", "Grand Cherokee", "WRANGLER"],
    "Jetour": ["TANK", "X70", "X90"],
    "KIA": ["Carnival", "K3", "K5", "Kicks", "MORNING", "NIRO", "Optima", "Picanto", "Rio", "Seltos", "Sorento", "Sportage"],
    "Land Rover": ["DEFENDER", "Defender 110", "Defender 130", "DEFENDER 90", "Discovery", "Discovery 3", "Discovery 4", "DISCOVERY SPORT", "FREELANDER", "FREELANDER 2", "Range Rover", "Range Rover Sports", "RANGE ROVER EVOQUE", "RANGE ROVER VELAR", "Range Rover Vogue"],
    "Lexus": ["CT", "ES", "GS", "GX 460", "IS 250", "IS500", "LS460", "LX 570", "LX600", "NX200", "NX300", "RX", "RX350"],
    "Mahindra": ["SCORPIO", "THAR", "XUV500"],
    "Mazda": ["ATENZA", "Axela", "BT-50", "CX-3", "CX-5", "CX-8", "CX-9", "Demio", "Familia Van", "Mazda2", "Mazda3", "Mazda6", "MPV", "Premacy"],
    "Mercedes-Benz": ["A Class", "Actros", "Actros 1841", "Actros 1843", "Actros 2541", "ACTROS 2542", "ACTROS 2544", "Actros 2545", "Actros 2546", "Actros 2554", "Actros 2632", "Actros 2635", "Actros 2636", "Actros 4140", "ACTROS 4140", "Actros 4141", "Arocs", "Atego 1218", "Atego 1222", "Atego 1223", "Atego 1224", "Atego 1229", "Atego 1230", "Atego 1524", "Atego 1527", "ATEGO 1530", "Atego 1630", "Atego 813", "Atego 815", "ATEGO 816", "Atego 818", "Atego 821", "B CLASS", "C CLASS", "C-180", "C-200", "C220", "C-300", "CLA-CLASS", "CLS-CLASS", "E Class", "E-200", "E-220", "E-250", "E-350", "G CLASS", "G63", "GLA-CLASS", "GLC", "GL-Class", "GLE Class", "GLK Class", "M Class", "ML 350", "ML Class", "S-Class", "S350", "S500", "VIANO", "SPRINTER"],
    "MG": ["MG OTHERS"],
    "Mitsubishi": ["ASX", "DELICA", "L200", "LANCER", "MISTRA", "MONTERO", "OUTLANDER", "PAJERO", "RVR", "TRITON"],
    "Mitsubishi Fuso": ["Canter", "Fighter", "Fuso", "Super Great"],
    "Nissan": ["AD VAN", "ALTIMA", "Armada", "CABSTAR", "CARAVAN", "CUBE 15X", "DAYZ", "DUALIS", "ELGRAND", "FAIRLADY", "JUKE", "Kicks", "LATIO", "LATIO X", "LEAF", "MARCH", "MURANO", "Navara", "NISSAN OTHERS", "NOAH", "Note", "NV200 Vanette Van", "PATROL", "QASHQAI", "RAUM", "ROGUE", "ROOX", "SAFARI", "SERENA", "SKYLINE", "Sunny", "SYLPHY", "TEANA XL", "TIIDA", "TITAN", "URVAN", "VANETTE", "WINGROAD", "XTRAIL"],
    "OTHER ALL": ["BMW others", "BUS", "BUICK OTHERS", "CITROEN OTHERS", "FAW OTHERS", "HONDA OTHERS", "KIA MOTORS OTHERS", "MG OTHERS", "NISSAN OTHERS", "Others", "OTHERS", "SPORT VERSION"],
    "PEUGEOT": ["2008", "208", "3008", "301", "308", "5008", "407"],
    "Pontiac": ["Vibe"],
    "Porsche": ["Cayenne", "macan"],
    "RENAULT": ["CLIO", "DUSTER", "KANGOO", "KOLEOS"],
    "Rolls Royce": ["Cullinan"],
    "Shanghai Shenlong": ["Datang"],
    "SKODA": ["KAROQ", "KODIAQ", "OCTAVIA", "SUPERB"],
    "SSANGYONG": ["ACTYON SPORT AX7", "ACTYON SPORTS AX7", "REXTON"],
    "Subaru": ["BRZ", "Forester", "IMPREZA", "IMPREZA G4", "IMPREZA SPORTS", "Legacy B4", "LEGACY TOURING WAGON", "OUTBACK", "XV"],
    "Suzuki": ["Alto", "BALENO", "Carry Truck", "Escudo", "JIMNY", "Swift", "SX4", "WAGON-R"],
    "Tesla": ["Model 3"],
    "Toyota": ["4Runner", "Allex", "Allion", "Alphard", "ALPHARD HYBRID", "ALTEZZA", "ALTEZZA GITA", "AQUA", "ARISTO", "AURIS", "AVALON", "AVENSIS SEDAN", "AVEVSIS WAGON", "BB", "BELTA", "BLADE", "BREVIS", "CAMI", "Camry", "CAMRY GRACIA", "CAMRY GRACIA SEDAN", "CAMRY GRACIA STATIONWAGON", "CARINA", "CELICA", "CELSIOR", "CENTURY", "CHASER", "CHR", "COASTER", "COROLLA", "COROLLA ALTIS", "Corolla Axio", "COROLLA CROSS", "Corolla Fielder", "Corolla Rumion", "COROLLA RUNX", "CORONA PREMIO", "CORSA", "CRESTA", "CROWN", "Crown Athlete Series", "Crown Kluger", "CROWN MAJESTA", "CROWN ROYAL SALOON", "CURREN", "CYNOS", "DUET", "ESTIMA", "ESTIMA AERAS", "ESTIMA EMINA", "ESTIMA HYBRID", "ESTIMA L", "ESTIMA LUCIDA", "ESTIMA T", "FJ Cruiser", "FORTUNER", "FUNCARGO", "GAIA", "GR YARIS", "GR86", "GRACE", "GRANACE", "GRAND HIACE", "GRAND VITARA", "GRANVIA", "Harrier", "HARRIER HYBRID", "HIACE COMMUTER", "HIACE REGIUS", "Hiace Van", "HIACE WAGON", "Highlander", "Hilux", "HILUX SURF", "IPSUM", "IQ", "ISIS", "Ist", "Kluger", "KLUGER HYBRID", "KLUGER V", "Land Cruiser", "LAND CRUISER 100", "LAND CRUISER 60", "LAND CRUISER 70", "LAND CRUISER 80", "Land Cruiser Hardtop", "Land Cruiser Pick up", "Land Cruiser Prado", "Levin", "Liteace", "LITEACE NOAH", "Liteace Truck", "LITEACE WAGON", "MARK II", "Mark X", "MARK X ZIO", "MARKII BLIT", "MARKII QUALIS", "MARKII WAGON", "MASTER ACE SURF", "MEGA CRUISER", "MIRAI", "MR2", "MRS", "NADIA", "NOAH", "OPA", "ORIGIN", "Porte", "PLATZ", "PORTE", "PREMIO", "PREVIA", "PRIUS", "PRIUS ALPHA", "PRIUS PHV", "PROBOX", "PROBOX WAGON", "PROGRES", "PRONARD", "Ractis", "RAIZE", "RAV4", "RAV4 PHV", "RAV4J", "RAV4L", "Regiusace Van", "RUMION", "RUSH", "SAI", "SCEPTER COUPE", "SCEPTER SEDAN", "SCEPTER STATIONWAGON", "SERA", "Sienta", "Spacio", "SPADE", "SPARKY", "STARLET", "SUCCEED VAN", "SUCCEED WAGON", "SUPRA", "TACOMA", "TERCEL", "TOWNACE", "Townace Van", "TOWNACE WAGON", "Toyoace", "TUNDRA", "Vanguard", "VELLFIRE", "Ventury", "VERISA", "VEROSSA", "Vitz", "VOLTZ", "Voxy", "Voxy Hybrid", "WILL CYPHA", "WILL VI", "WILL VS", "WINDOM", "Wish", "YARIS", "YARIS CROSS"],
    "Volkswagen": ["Amarok", "ARTEON", "Beetle", "BORA", "Golf", "Golf Variant", "Jetta", "lavida", "Passat", "POLO", "Scirocco", "Sharan", "Tiguan", "Touareg", "Touran"],
    "VOLVO": ["S60", "S80", "V40", "XC60", "XC90"],
    "YUTONG": ["BUS"],
}

# Original model rows whose make cannot be reliably inferred from the label alone.
# They remain available for catalogue maintenance and are never silently cross-assigned.
REVIEW_MODELS = [
    "CF", "DISCOVERY SPORT", "ESCORT", "LX470", "P Series", "U27", "ZX52",
    "114", "124", "140H", "140-H", "145", "155 DC CAB-OVER", "180SX",
    "1824", "1827", "1831", "1833", "1840", "195 DC CAB-OVER",
    "2008", "210", "250", "2540", "300 Series", "3 Ton", "310", "311",
    "312", "313", "315", "317", "320", "323", "324", "325", "328", "329",
    "330", "336", "365", "371 HP", "375 HP", "375HP", "3844 (2016)",
    "400 HP", "520I", "523", "640", "690", "699-H", "750", "817",
    "8FGL15", "94", "Aero Star", "Bongo", "Bongo Frontier", "Bongo III",
    "Bongo Truck", "C7h", "C9h", "CF 65", "CF 75", "CF 85", "Civilian",
    "Condor", "Datang", "Destroyer 05", "Double Drive Tipper", "DX 140",
    "Eurocargo", "EXR", "FE", "FH", "FI (2024)", "FL", "FM", "FR160",
    "FT 440", "FVR", "G420", "G700", "Grafter", "HL770", "HX 140",
    "HX60", "IQ100G", "IQ100X", "IQ130G", "JS160", "KAT", "KX101",
    "LF", "LF 150", "LF 45", "P230", "P280", "P360", "P420", "PC200",
    "PC220", "PC350", "Prima 4x2 (2014)", "PRIMEMOVER", "R 500",
    "R Series", "R420", "R480", "R60", "SCF 3004 (2024)", "SK 1922",
    "SK 2629", "SK 2631", "SK 2635", "SK 2638", "SK 3234", "SK2544",
    "SLK6126", "SY215C", "TGA", "TGL", "TGM", "TGS", "TGX", "Tipper (2024)",
    "Truck (2009)", "UD", "ZX130", "ZX200", "ZX240", "ZX350", "ZX450",
    "ZX65", "ACTYON SPORT AX7", "Atego 1218", "Canter", "Dyna",
    "Forward", "Super Great", "Others", "OTHERS", "BUS", "DOUBLE CAB",
    "Double Cab", "PICKUP D/CAB", "SMART CAB", "SPORT VERSION",
]

def models_for_make(make: str) -> list[str]:
    """Return unique display names for a make, preserving first-seen order."""
    return list(dict.fromkeys(MODEL_MAP.get(make, [])))

def model_options(make: str) -> list[str]:
    return models_for_make(make)
