# Copyright (c) 2026, SEARCH and contributors
# For license information, please see license.txt

import frappe
from frappe import _
import datetime
from dateutil.relativedelta import relativedelta
import json
from frappe.model.document import Document


# ── Master data: Areas, Villages, Diagnoses, Medicines ──────────────────────
# All derived from Code1 sheet (07-07-2026 form version)

AREAS = [
    {"code": 1, "name": "Dhanora_Rangi"},
    {"code": 2, "name": "Karwafa"},
    {"code": 3, "name": "Yerkad"},
    {"code": 4, "name": "Murumgaon"},
    {"code": 5, "name": "Pendhri"},
]

# Villages keyed by area_code (Marathi names with numeric codes)
VILLAGES = {
    1: [
        (1,"कन्‍हाळटोला सालेभट्टी"),(2,"तोडे"),(3,"गातापेडी"),(4,"पांढरसडा"),(5,"फाशीटोला"),
        (6,"कन्‍हाळगांव"),(7,"दुसानटोला"),(8,"मोहली टोला"),(9,"भुरानटोला"),(10,"मिचगांव बु"),
        (11,"गुजनवाडी"),(12,"मासरगाटा"),(13,"बोरी"),(14,"निमनवाडा"),(15,"मिचटोला"),
        (16,"सालईटोला"),(17,"सिंगापूर"),(18,"काकडयेली"),(19,"लेखा"),(20,"दुधमाळा"),
        (21,"राजोली"),(22,"मोहली"),(23,"मिचगांव खु"),(24,"निमगांव"),(25,"साखेरा"),
        (26,"खुटगांव"),(27,"मेंढाटोला"),(28,"गट्टेपायली"),(29,"होरेकसा"),(30,"महावाडा गिरोला"),
        (31,"गिरोला"),(32,"उदेगांव"),(33,"परसवाडी"),(34,"मेंढा"),(35,"येरंडी"),
        (36,"उशिरपार"),(37,"साखेराटोला"),(190,"नवरगाव"),(192,"खेडी-(मोवाड)"),(193,"जेवलवाही"),
        (195,"ईरपूंडी"),(196,"गोडलवाही"),(197,"परसविहीर"),(198,"ईरूपटोला"),(199,"मुस्का"),
        (200,"सायगाव"),(228,"रांगी"),(229,"देउळगांव"),(230,"शिवगट्टा"),
    ],
    2: [
        (38,"हेटी"),(39,"गोडलवाहीटोला"),(40,"हिपानेर"),(41,"तहकापार"),(42,"पदाबोरीया"),
        (43,"पाथरगोटा - कारवाफा"),(44,"तळोधी"),(45,"हनपायली"),(46,"गुमडी"),(47,"लाडझोरा"),
        (48,"पुलखल"),(49,"मिचगांव"),(50,"मरकेगांव चिचोडा"),(51,"जप्‍पी"),(52,"तुकुम"),
        (53,"चिचोडा"),(54,"गट्टा"),(55,"मुरगांव"),(56,"पालखेडा"),(57,"रेंगादंडी"),
        (58,"खरकाडी"),(59,"मरकेगांव तुकुम"),(60,"कुथेगांव"),(61,"रेखाटोला"),(62,"झरी"),
        (63,"कन्‍हाळटोला"),(64,"फुलबोडी"),(65,"पुस्‍टोला"),(66,"भापडा"),(67,"येडमपायली पुस्‍टोला लहान"),
        (68,"येडमपायली मुरगांव मोठी"),(69,"भेंडीकन्‍हार"),(70,"हरांडा"),(71,"गोटा"),(72,"कोकडकसा"),
        (73,"भिमपूर"),(74,"सिंसूर - चिचोडा"),(75,"रोंडावाही"),(76,"पाथरगोटा - गट्टा"),(77,"कचकल"),
        (78,"तुळमेळ"),(79,"येडसगोंदी"),(80,"घोडेझरी"),(81,"कुपानेर"),(82,"कोंदावाही"),
        (201,"घोटेविहीर"),(202,"मक्केपायली"),(203,"चातगाव"),(204,"चातगाव टोला"),(205,"कटेझरी"),
        (206,"कुडकवाही"),(207,"कोपागुडा"),(208,"जांभळी झोरा"),(209,"कारवाफा"),(210,"नवेगाव"),
        (211,"गायडोंगरी"),(212,"जांभळी"),(213,"जांभळीटोला"),(214,"सीताटोला"),
    ],
    3: [
        (83,"ढवळी"),(84,"खेडी - रांगी"),(85,"चुडीयाल"),(86,"सालेभट्टी मुस्‍का"),(87,"बांधोना"),
        (88,"महावाडा-चिंगली"),(89,"अस्‍वलपार"),(90,"सिंसुर मोहली"),(91,"मेटेजांगदा"),(92,"सिताटोला मोडेभट्टी"),
        (93,"तोयागोंदी"),(94,"भुसपपुडो"),(95,"पुसावंडी"),(96,"करंगामी टोला"),(97,"सिंसुर- पन्‍नेमारा"),
        (98,"कोलारबोडी"),(99,"निमगांव मुस्‍का"),(100,"मोवाड"),(101,"चिचोली"),(102,"जपतलाई"),
        (103,"येरकड"),(104,"सुरसुंडी"),(105,"चिंगली"),(106,"जांगदा"),(107,"मोडेभट्टी"),
        (108,"सोडे"),(109,"तळेगांव"),(110,"डोंगरहुड"),(111,"अर्जुनी"),(112,"वाघभुमी"),
        (113,"कुसुमटोला"),(114,"रेंगाटोला"),(115,"टविटोला"),(116,"गट्टानेली"),
    ],
    4: [
        (117,"तुमडीकसा"),(118,"खेडेगाव"),(119,"फुलकोडो"),(120,"केहकावाही"),(121,"रामपुर"),
        (122,"देवसुर"),(123,"वडगाव कोसमी"),(124,"किसनेली"),(125,"गुरेकसा"),(126,"मर्मा"),
        (127,"सिन्‍देसुर -येरकड"),(128,"ईरपधोडरी"),(129,"कवडीकसा"),(130,"करेम-यान"),(131,"भेाजगटटा"),
        (132,"आंबेझरी"),(133,"बेलगाव"),(134,"आमपायली"),(135,"उमलपाल"),(136,"कुलभटटी"),
        (137,"सावरगाव"),(138,"कोसमी क्र.१"),(139,"कटेझरी"),(140,"पन्‍नेमारा"),(141,"खांबाळा"),
        (142,"गोटाटोला"),(143,"बोधनखेडा"),(144,"हिरंगे"),(145,"बंधुर"),(146,"दराची सुरसुंडी"),
        (147,"रीडवाही"),(148,"मुंजालगोंदी"),(191,"लहान झेलिया"),(218,"मकदंड"),(219,"मरकेगाव"),
        (220,"चारवाही"),(221,"मुरझर"),(222,"भटमऱ्यांन"),(223,"रेगांगाव"),(224,"मुरुमगांव"),
        (225,"गजामेंढी"),(226,"मोरचूल"),(227,"कनगडी"),
    ],
    5: [
        (149,"डब्‍बा"),(150,"कांदाळी"),(151,"करेमरका"),(152,"मासानदी"),(153,"ढोरगटटा"),
        (154,"पेकिनमुडझा"),(155,"मोहगाव"),(156,"पावेटोला"),(157,"रेचा"),(158,"कामनगड"),
        (159,"खरगी"),(160,"पळसगाव"),(161,"झाडापापडा"),(162,"बोटेहुर"),(163,"समलपुर"),
        (164,"हटांनझुर"),(165,"बोधीन"),(166,"सालेभटटी"),(167,"चव्‍हेला"),(168,"सावंगा बु."),
        (169,"दुर्गापुर"),(170,"कनेली"),(171,"मुंगनेर"),(172,"पयडी"),(173,"रानवाही"),
        (174,"हाडापेठ"),(175,"सावंगा खु"),(176,"मंगेवाडा"),(177,"कामतळा"),(178,"केसनेर"),
        (179,"रोपीनगटटा"),(180,"हटझर"),(181,"आलकनार"),(182,"मोरचुल"),(183,"चुटिंगटोला"),
        (184,"पावरवेल"),(185,"पवनी"),(186,"कोवानटोला"),(187,"माळंदा"),(188,"वडगाव चिचोली"),
        (189,"दराची - चव्‍हेला"),(194,"कोंडेखल"),(215,"पेंढरी"),(216,"येनगाव"),(217,"चिमरीकल"),
    ],
}

# Standard village prefix mapping as used in the MMU register sheet
VILLAGE_PREFIXES = {
    1: 'KAN', 2: 'TOD', 3: 'GAT', 4: 'PAN', 5: 'FAS', 6: 'KAN', 7: 'DUS', 8: 'MOH', 9: 'BHU', 10: 'MICB',
    11: 'GUJ', 12: 'MAS', 13: 'BOR', 14: 'NIM', 15: 'MICH', 16: 'SAL', 17: 'SIN', 18: 'KAK', 19: 'LEK', 20: 'DUD',
    21: 'RAJ', 22: 'MOH', 23: 'MICK', 24: 'NIM', 25: 'SAK', 26: 'KHU', 27: 'MEN', 28: 'GAT', 29: 'HOR', 30: 'MAH',
    31: 'GIR', 32: 'UDE', 33: 'PAR', 34: 'MEN', 35: 'YER', 36: 'USH', 37: 'SAK', 38: 'HET', 39: 'GOD', 40: 'HIP',
    41: 'TAH', 42: 'PAD', 43: 'PAT', 44: 'TAL', 45: 'HAN', 46: 'GUM', 47: 'LAD', 48: 'PUL', 49: 'MIC', 50: 'MAR',
    51: 'JAP', 52: 'TUK', 53: 'CHI', 54: 'GAT', 55: 'MUR', 56: 'PAL', 57: 'REN', 58: 'KHA', 59: 'MAR', 60: 'KUT',
    61: 'REK', 62: 'ZAR', 63: 'KAN', 64: 'FUL', 65: 'PUS', 66: 'BHA', 67: 'YED', 68: 'YED', 69: 'BHE', 70: 'HAR',
    71: 'GOT', 72: 'KOK', 73: 'BHI', 74: 'SIN', 75: 'RON', 76: 'PAT', 77: 'KAC', 78: 'TUL', 79: 'YED', 80: 'GHO',
    81: 'KUP', 82: 'KON', 83: 'DHA', 84: 'KHE', 85: 'CHU', 86: 'SAL', 87: 'BAN', 88: 'MAH', 89: 'ASW', 90: 'SIN',
    91: 'MET', 92: 'SIT', 93: 'TOY', 94: 'BHU', 95: 'PUS', 96: 'KAR', 97: 'SIN', 98: 'KOL', 99: 'NIM', 100: 'MOW',
    101: 'CHI', 102: 'JAP', 103: 'YER', 104: 'SUR', 105: 'CHI', 106: 'JAN', 107: 'MOD', 108: 'SOD', 109: 'TAL', 110: 'DON',
    111: 'ARJ', 112: 'WAG', 113: 'KUS', 114: 'REN', 115: 'TAV', 116: 'GAT', 117: 'TUM', 118: 'KHE', 119: 'FUK', 120: 'KEH',
    121: 'RAM', 122: 'DEV', 123: 'VAD', 124: 'KIS', 125: 'GUR', 126: 'MAR', 127: 'SIN', 128: 'IRP', 129: 'KAV', 130: 'KAR',
    131: 'BHO', 132: 'AMB', 133: 'BEL', 134: 'AAM', 135: 'UMR', 136: 'KUL', 137: 'SAV', 138: 'KOS', 139: 'KAT', 140: 'PAN',
    141: 'KHA', 142: 'GOT', 143: 'BOD', 144: 'HIR', 145: 'BAN', 146: 'DAR', 147: 'RID', 148: 'MUN', 149: 'DAB', 150: 'KAN',
    151: 'KAR', 152: 'MAS', 153: 'DHO', 154: 'PEK', 155: 'MOH', 156: 'PAV', 157: 'REC', 158: 'KAM', 159: 'KHA', 160: 'PAL',
    161: 'ZAD', 162: 'BOT', 163: 'SAM', 164: 'HAT', 165: 'BOD', 166: 'SAL', 167: 'CHV', 168: 'SAVB', 169: 'DUR', 170: 'KAN',
    171: 'MUNG', 172: 'PAY', 173: 'RAN', 174: 'HAD', 175: 'SAVK', 176: 'MAN', 177: 'KAM', 178: 'KES', 179: 'ROP', 180: 'HAT',
    181: 'AAL', 182: 'MOR', 183: 'CHU', 184: 'PAW', 185: 'PAW', 186: 'KOV', 187: 'MAL', 188: 'VAD', 189: 'DAR', 190: 'NAV',
    191: 'ZEL', 192: 'KHE', 193: 'JEW', 194: 'KON', 195: 'IRP', 196: 'GOD', 197: 'PAR', 198: 'IRP', 199: 'MUS', 200: 'SAY',
    201: 'GHO', 202: 'MAK', 203: 'CHA', 204: 'CHA', 205: 'KAT', 206: 'KUD', 207: 'KOP', 208: 'JAM', 209: 'KAR', 210: 'NAV',
    211: 'GAY', 212: 'JAM', 213: 'JAM', 214: 'SIT', 215: 'PEN', 216: 'YEN', 217: 'CHI', 218: 'MAK', 219: 'MAR', 220: 'CHA',
    221: 'MUR', 222: 'BHA', 223: 'REG', 224: 'MUR', 225: 'GAJ', 226: 'MOR', 227: 'KAN', 228: 'RAN', 229: 'DEU', 230: 'SHI',
}

VILLAGE_NAME_TO_CODE = {}
for _vlist in VILLAGES.values():
    for _code, _vname in _vlist:
        VILLAGE_NAME_TO_CODE[_vname] = _code


DIAGNOSES = [
    (0,"Blank"),(1,"Anemia"),(2,"Ante natal care [ANC]"),(3,"Appendicitis"),(4,"Arthralgia"),
    (5,"Ascites"),(6,"Avascular Necrosis"),(7,"Back Pain"),(8,"Balanitis"),(9,"Bell's Palsy"),
    (10,"Benign Prostatic Hyperplasia [BPH]"),(11,"Bird Mite"),(12,"Bleeding Disorder"),
    (13,"Blepharitis"),(14,"Blocked nose / Rhinitis"),(15,"Bone Marrow Depression"),
    (16,"Breast Cancer"),(17,"Breast Feeding Problems"),(18,"Breast Pain / Mastalgia"),
    (19,"Bronchial Asthma"),(20,"Anemia"),(21,"Burns"),(22,"Calcaneal Spur"),
    (23,"Cancer [Any site other than Oral and Breast Cancer]"),(24,"Candidiasis"),
    (25,"Carcinoma [any site]"),(26,"Carpal Tunnel Syndrome"),(27,"Cataract [C]"),
    (28,"Cataract [NC]"),(29,"Cauliflower Ear"),(30,"Cellulitis [C]"),(31,"Chalazion"),
    (32,"Chest Pain [Cardiac]"),(33,"Chicken Pox"),(34,"Chikungunya"),(35,"Chloasma"),
    (36,"Cholelithiasis"),(37,"Cleft Palate/Cleft Lip [C]"),(38,"Clubfoot [C]"),(39,"Clubfoot [NC]"),
    (40,"Coeliac Disease"),(41,"Colitis"),(42,"Bursitis"),(43,"Cataract"),(44,"Cellulitis"),
    (45,"Cerebral Atropy"),(46,"Cervical spondylosis"),(47,"Cervicitis"),(48,"Chest Pain"),
    (49,"Parotitis [Mumps]"),(50,"Chronic Obstructive Pulmonary Diseases [Bronchitis, Asthma, Emphysema,Bronchiolitis]"),
    (51,"Chronic Suppurative Otitis Media [CSOM]"),(52,"Collitis"),(53,"Congenital Heart Disease"),
    (54,"Conjunctivitis"),(55,"Constipation"),(56,"Cough"),(57,"Cracked Heel"),(58,"Cyst"),
    (59,"Dacrocystitis [Excess watering of Eyes]"),(60,"Lump [Any site]"),(61,"Pain [Any others]"),
    (62,"Dermatitis"),(63,"Dermoid Cyst"),(64,"Developmental Delay/ Cerebral Palsy"),
    (65,"Deviated Nasal Septum [DNS]"),(66,"Diabetes Mellitus"),(67,"Diarrhea"),
    (68,"Disc Prolapse"),(69,"Fracture [Any]"),(70,"Dysmenorrhea [Period Pain]"),
    (71,"Ear Ache"),(72,"Ear Wax"),(73,"Eczema"),(74,"Elbow Pain"),
    (75,"Epilepsy [Seizure/ Fits]"),(76,"Essential Tremor"),(77,"Eye Cancer"),
    (78,"Facial Palsy"),(79,"Fever"),(80,"Molluscum Contagiosum"),(81,"Foot Pain"),
    (82,"Foreign Body in Ear"),(83,"Foul Smelling of Urine"),(84,"Fracture"),
    (85,"Frozen Shoulder"),(86,"Fungal Infection"),(87,"Furuncle"),(88,"Ganglion"),
    (89,"Club Foot"),(90,"Neurofibromatosis"),(91,"Geographic Tongue"),
    (92,"Loss of Speech [Mute]"),(93,"Giddiness [Diziness]"),(94,"Gingivitis"),
    (95,"Glossitis"),(96,"Hand Pain"),(97,"Headache"),(98,"Health Check-up"),
    (99,"Hemorrhoids [Piles]"),(100,"Heart Disease"),(101,"Heel Pain"),(102,"Pica"),
    (103,"Hernia"),(104,"Hip Pain"),(105,"Hydrocele"),(106,"Hypertension"),
    (107,"Polio myelitis"),(108,"Infertility"),(109,"Ulcer [Any kind, Any Place]"),
    (110,"Injury"),(111,"Insect Bite"),(112,"Insomnia"),
    (113,"Irritable Bowel Syndrome [IBD]"),(114,"Itching in the Ear"),
    (115,"Ichthyosis [Dry skin]"),(116,"Joint Pain"),(117,"Keloid"),(118,"Hemangioma"),
    (119,"Knee Pain"),(120,"Kyphosis/Scoliosis"),(121,"Lactating Mother Check Up"),
    (122,"Leprosy"),(123,"Limb Pain"),(124,"Lip Itching"),(125,"Lipoma"),
    (126,"Lipomatosis"),(127,"Loss of Appetite [LOA / Decreased Appetite]"),
    (128,"Loss of Hearing"),(129,"Lower respiratory tract infection (LRTI)"),
    (130,"Kidney diseases"),(131,"Malaria"),
    (132,"Malnutrition [ PEM / SAM / MAM / Under nutrition/ Underweight ]"),
    (133,"Liver diseases"),(134,"Mechanical Low Back Pain / Low Back Pain / LBP"),
    (135,"Melasma"),(136,"Mental Retardation"),(137,"Migraine"),(138,"Muscular Pain"),
    (139,"Musculoskeletal Pain"),(140,"Mylagia [General Body ache]"),(141,"Nausea"),
    (142,"Neck Pain"),(143,"Nephrotic Syndrome"),(144,"Generalised weakness [kamjori]"),
    (145,"Numbness and/ or Tingling"),(146,"Obesity"),
    (147,"Obsessive Compulsion Disorder [OCD]"),
    (148,"Old Treated Case of Tuberculosis [Old TB]"),
    (149,"Onychomycosis [Fungal Nail infeection]"),(150,"Oral Cancer"),
    (151,"Oral Sub Mucus Fibrosis [OSMF]"),(152,"Orchitis"),
    (153,"Osteoarthritis Knee [OA Knee]"),(154,"Osteochondritis"),(155,"Osteomylitis"),
    (156,"Pedel Edema"),(157,"Pelvic Inflammatory Disease [PID]"),(158,"Phimosis"),
    (159,"Pityriasis versicolor infection"),(160,"Plantar fasciitis"),
    (161,"Pleural Effusion"),(162,"Pneumonia"),
    (163,"Poly Cystic Overian Diseases [PCOD/PCOS]"),(164,"Post Natal Care [PNC]"),
    (165,"Procedentia"),(166,"Psoriasis"),(167,"Pharyngitis/Laryngitis"),
    (168,"Pterygium"),(169,"Pyoderma"),(170,"Pyorrhea"),
    (171,"Arthitis/Polyarthritis"),(172,"Radiculopathy"),
    (173,"Refractive Error[Myopia/Hypermetropia]"),(174,"Renal Calculi"),
    (175,"Rheumatoid Arthritis"),(176,"Wrist Drop"),(177,"Scabies"),
    (178,"Scapular Dyskinesia"),(179,"Schizophrenia"),(180,"Shoulder Pain"),
    (181,"Sickle Cell Disease [SS pattern]"),(182,"Spondylosis"),(183,"Squint"),
    (184,"Stomatitis"),
    (185,"Stroke [Hemiplegia / Paraplegia/ Quadriplegia]"),(186,"Stye"),
    (187,"Swelling in Maxilla"),(188,"Malunion [Any kind, Any Joints]"),
    (189,"Tenis Elbow"),(190,"Tenosynovitis"),(191,"Thyroglossal duct cyst"),
    (192,"Thyroid Diseases"),(193,"Tinea infection"),(194,"Toe Pain"),
    (195,"Tonsillitis"),(196,"Tooth Decay"),(197,"Tooth Sensitivity"),(198,"Toothache"),
    (199,"Trauma Eye"),(200,"Tubal block"),(201,"Typhoid"),
    (202,"Ulner Nurve Compression"),
    (203,"Upper Respiratory Tract Infection [URTI / URI / Common cold]"),
    (204,"Urinary Tract Infection [UTI]"),(205,"Urticaria"),(206,"Uterine Fibroid"),
    (207,"Vaginitis"),(208,"Varicose veins"),(209,"Vertigo"),(210,"Vitamin Deficiency"),
    (211,"Vitiligo"),(212,"Vomiting"),
    (213,"GERD [Gastroesophageal reflux disease,Gastritis,Indigestion,Acidity,Dyspepsia,Acid Peptic Disease]"),
    (214,"Worm Infestation"),(215,"Wound"),(216,"Wrist Pain"),
    (217,"Sickle Cell Disease [AS pattern]"),(218,"Suspected Tuberculosis"),
    (219,"Newly Diagnosed for  Tuberculosis"),(220,"Tuberculosis On Treatment"),
    (221,"Warts"),(222,"Sickle Cell  Suspected"),(223,"Lymphadenopathy"),
    (224,"Cleft Palate/Cleft Lip"),(225,"Other"),
    # Dental diagnoses (code 6)
    (226,"Dental Check-up"),(227,"Dental- ?CA Oral cavity"),
    (228,"Dental- Aphthous ulcer"),(229,"Dental- CA oral cavity"),
    (230,"Dental- Geographic tongue"),(231,"Dental- Gingivitis"),
    (232,"Dental- Glossitis"),(233,"Dental- Leukoplakia/ Erythroplakia"),
    (234,"Dental- Malocclusion"),(235,"Dental- NIL"),
    (236,"Dental- Oral submucous fibrosis (OSMF)"),
    (237,"Dental- Periapical abscess"),(238,"Dental- Pericoronitis"),
    (239,"Dental- Periodontitis"),(240,"Dental- Pulpitis"),
    (241,"Dental- Reversible pulpitis"),(242,"Dental- Tobacco pouch keratosis"),
    (243,"Dental- Xerostomia"),(244,"Dental- Routine Screening"),
]

MEDICINES = [
    (1,"Blank"),(2,"ACT [1-4yrs]/Syrup/20mg"),(3,"ACT [5-8yrs]/Tablet/40mg"),
    (4,"ACT [9-12yrs]/Tablet/60mg"),(5,"ACT [Adults]/Tablet/80mg"),
    (6,"Albendazole/Syrup/200mg in 5ml [10ml]"),(7,"Albendazole/Tablet/400mg"),
    (8,"Amitriptyline/Tablet/10mg"),(9,"Amitriptyline/Tablet/25mg"),
    (10,"Amlodipine/Tablet/5mg"),(11,"Amoxicillin/Capsule/500mg"),
    (12,"Amoxicillin/Capsule/250mg"),(13,"Amoxicillin/Syrup/125mg in 5ml [60ml]"),
    (14,"Antacid/Tablet/"),(15,"Aspirin/Tablet/75mg"),(16,"B-Complex [BC]/Tablet"),
    (17,"Betamethasone/Ointment/0.1% [20gms]"),(18,"Calcium/Tablet/500mg"),
    (19,"Carbamazepine/Tablet/200 mg"),(20,"Cetrizine/Tablet/10mg"),
    (21,"Chloroquine/Tablet/155mg"),(22,"Ciprofloxacin/Tablet/500mg"),
    (23,"Ciprofloxacin/eye-ears drops/0.3% [10ml]"),(24,"Clonazepam/Tablet/0.25mg"),
    (25,"CPM-Chlorpheniramine/Tablet/4mg"),(26,"Deriphylline/Tablet/77-23mg"),
    (27,"Diclofenac/Tablet/50mg"),(28,"Diclofenac/Gel/1% [30gms]"),
    (29,"Dicyclomine/Tablet/20mg"),(30,"Doxycycline/Capsule/100mg"),
    (31,"Bisacodyl(Dulcolax)/Tablet/5mg"),(32,"Fluconazole/Tablet/150mg"),
    (33,"Fluoxetine/Capsule/20 mg"),(34,"Folic Acid/Tablet/5mg"),
    (35,"FS-Ferrous Sulphate(Iron)/Tablet/60mg"),(36,"Hydrochlorothiazide/Tablet/25mg"),
    (37,"Hydroxyurea/Capsule/500mg"),(38,"Ibuprofen/Tablet/400mg"),
    (39,"FS-Ferrous Sulphate(Iron)/Syrup/100mg in 5ml [200ml]"),
    (40,"Ivermectin/Tablet/6mg"),(41,"Furosemide(Lasix)/Tablet/40mg"),
    (42,"Lignocaine/Gel/2% [30gms]"),(43,"Metoclopramide/Tablet/10mg"),
    (44,"Metformin/Tablet/500mg"),(45,"Metronidazole/Tablet/400mg"),
    (46,"Metronidazole/Syrup/200mg in 5ml [60ml]"),(47,"Miconazole/Ointment/2% [15gms]"),
    (48,"Multivitamin/Tablet"),(49,"Norflox/Tablet/400mg"),(50,"Ondansetrone/Tablet/4mg"),
    (51,"Omeprazole/Capsule/20mg"),(52,"ORS-Oral Rehydration Salt/Powder"),
    (53,"Paracetamol/Syrup/125mg in 5ml [60ml]"),(54,"Paracetamol/Tablet/500mg"),
    (55,"Permithrine/Lotion/5% [50ml]"),(56,"Phenobarbitone/Tablet/60mg"),
    (57,"Phenytoin/Tablet/100mg"),(58,"Prednisolone/Tablet/10mg"),
    (59,"Primaquine/Tablet/7.5mg"),(60,"Propranolol/Tablet/10mg"),
    (61,"Ranitidine/Tablet/150mg"),(62,"Salbutamol/Tablet/4mg"),
    (63,"Framycetin (Soframycin)/ointment/0.5% [15gms]"),
    (64,"Co-trimoxazole(Cotra/Septran)/Syrup/200-40mg in 5ml [50ml]"),
    (65,"Silver Nitrate (Silverex)/ointment/1% [15gms]"),
    (66,"Sodium Valproate/Tablet/200mg"),(67,"Prochlorperazine(Stemitil)/Tablet/5mg"),
    (68,"Tranexamic Acid/Tablet/500mg"),(69,"Whitfield's ointment/ointment/6% [25gms]"),
    (70,"Adrenaline/Injection/1mg in 1ml [1ml]"),
    (71,"Atropine/Injection/0.6mg in 1ml [1ml]"),
    (72,"Avil-Pheniramine/Injection/22.75mg in 1ml [2ml]"),
    (73,"Deriphylline/Injection/55mg in 1ml [2ml]"),
    (74,"Dexamethasone/Injection/4mg in 1ml [2ml]"),
    (75,"Diazepam/Injection/5mg in 1ml [2ml]"),
    (76,"Diclofenac/Injection/75mg in 1ml [1ml]"),
    (77,"Frusemide (Lasix)/Injection/10mg in 1ml [2ml]"),
    (78,"Lignocaine/Injection/20mg in 1ml [30ml]"),
    (79,"Metaclopramide(Perinorm)/Injection/5mg in 1ml [2ml]"),
    (80,"Paracetamol/Injection/150mg in 1ml [2ml]"),
    (81,"T T -Tetanus Toxoid/Injection/4Fl units in 0.5ml [0.5ml]"),
    (82,"ASV-Anti Snake Venom/Injection/10ml"),
]

REFERRAL_OPTIONS = [
    "No", "Not Applicable", "SEARCH", "Govt. Hospital Gadchiroli",
    "Other Govt. Hospital", "Private Gadchiroli hospital",
    "Other Private Hospital", "SEARCH Surgery",
]


class MMUPatientRecord(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF
		from mmu.mmu.doctype.mmu_patient_record_medicine.mmu_patient_record_medicine import MMUPatientRecordMedicine

		age_days: DF.Int
		age_months: DF.Int
		age_years: DF.Int
		area_code: DF.Int
		area_name: DF.Data | None
		census_match: DF.Link | None
		census_member_id: DF.Data | None
		date_of_visit: DF.Date
		dental_diagnosis: DF.Data | None
		dental_diagnosis_2: DF.Data | None
		diag_code_1: DF.Int
		diag_code_2: DF.Int
		diag_code_3: DF.Int
		diag_code_4: DF.Int
		diag_code_5: DF.Int
		diag_code_6: DF.Int
		diag_code_dental_1: DF.Int
		diag_code_dental_2: DF.Int
		diagnosis_1: DF.Data | None
		diagnosis_2: DF.Data | None
		diagnosis_3: DF.Data | None
		diagnosis_4: DF.Data | None
		diagnosis_5: DF.Data | None
		diagnosis_6: DF.Data | None
		followup_chronic_disease: DF.Literal["", "Yes", "NO"]
		followup_diabetes: DF.Literal["", "Yes", "NO"]
		followup_hypertension: DF.Literal["", "Yes", "NO"]
		match_confidence: DF.Float
		match_status: DF.Literal["Unmatched", "Auto-Matched", "Multiple Matches", "Manually Verified"]
		matched_member_age: DF.Int
		matched_member_name: DF.Data | None
		medicines: DF.Table[MMUPatientRecordMedicine]
		naming_series: DF.Literal["MMU-REC-.YYYY.-.#####"]
		patient_name: DF.Data | None
		patient_newly_diag: DF.Literal["", "Yes", "No"]
		patient_referral: DF.Link | None
		patient_referred: DF.Data | None
		patient_referred_by_doctor: DF.Data | None
		patient_referred_where: DF.Data | None
		patient_sex: DF.Literal["", "Male", "Female", "Other"]
		patient_unique_id: DF.Data
		total_age: DF.Float
		village_code: DF.Int
		village_name: DF.Link | None
	# end: auto-generated types

	def before_validate(self):
		self.flags.ignore_links = True

	def before_insert(self):
		if not self.patient_unique_id and (self.village_code or self.village_name):
			next_data = get_next_patient_id(self.village_code, self.village_name)
			if next_data.get("next_id"):
				self.patient_unique_id = next_data.get("next_id")

	def after_insert(self):
		"""Preliminary auto-match on creation — exact matches get auto-saved,
		multiple matches are flagged for admin review."""
		self.match_with_census()

	def _get_census_matches(self):
		"""
		Core matching logic: find Census Family Member records matching patient.
		Returns a list of match dicts with confidence scores.
		Does NOT save anything — caller decides what to do with results.
		"""
		return get_census_matches_helper(
			patient_name=self.patient_name,
			village_code=self.village_code,
			village_name=self.village_name,
			patient_sex=self.patient_sex,
			patient_age=int(self.age_years or self.total_age or 0)
		)

	def match_with_census(self):
		"""
		Preliminary auto-match on insert.
		- Exact match (100% confidence) → auto-save as Auto-Matched
		- Multiple matches → flag as Multiple Matches for admin review
		- No matches → Unmatched
		"""
		if self.match_status == "Manually Verified":
			return

		matches = self._get_census_matches()

		if not matches:
			self._set_unmatched()
			return

		# Check for exact match (100% confidence)
		exact_matches = [m for m in matches if m["confidence"] == 100.0]

		if len(exact_matches) == 1:
			match = exact_matches[0]
			self.census_match = match["household"]
			self.census_member_id = match.get("member_id") or f"{match['household']}-{match.get('identification_number', 1)}"
			self.matched_member_name = match["member_name"]
			self.matched_member_age = match["age"]
			self.match_confidence = match["confidence"]
			self.match_status = "Auto-Matched"
			try:
				self.db_set({
					"census_match": self.census_match,
					"census_member_id": self.census_member_id,
					"matched_member_name": self.matched_member_name,
					"matched_member_age": self.matched_member_age,
					"match_confidence": self.match_confidence,
					"match_status": self.match_status,
				})
			except Exception:
				pass
			frappe.msgprint("Patient is a citizen already (Exact Census match found).", alert=True)

		elif len(matches) == 1:
			# Single non-exact match — auto-save but with lower confidence
			match = matches[0]
			self.census_match = match["household"]
			self.census_member_id = match.get("member_id") or f"{match['household']}-{match.get('identification_number', 1)}"
			self.matched_member_name = match["member_name"]
			self.matched_member_age = match["age"]
			self.match_confidence = match["confidence"]
			self.match_status = "Auto-Matched"
			try:
				self.db_set({
					"census_match": self.census_match,
					"census_member_id": self.census_member_id,
					"matched_member_name": self.matched_member_name,
					"matched_member_age": self.matched_member_age,
					"match_confidence": self.match_confidence,
					"match_status": self.match_status,
				})
			except Exception:
				pass

		else:
			# Multiple matches — flag for admin review
			self.match_status = "Multiple Matches"
			try:
				self.db_set({
					"match_status": self.match_status,
				})
			except Exception:
				pass

	def _set_unmatched(self):
		self.match_status = "Unmatched"
		self.census_match = None
		self.census_member_id = None
		self.matched_member_name = None
		self.matched_member_age = 0
		self.match_confidence = 0.0
		try:
			self.db_set({
				"census_match": None,
				"census_member_id": None,
				"matched_member_name": None,
				"matched_member_age": 0,
				"match_confidence": 0.0,
				"match_status": "Unmatched",
			})
		except Exception:
			pass


MARATHI_TO_CENSUS_VILLAGE = {
	"राजोली": "Rajoli",
	"कन्‍हाळटोला सालेभट्टी": "Kanhalatola (Salebhatti)",
	"तोडे": "Tode",
	"गातापेडी": "Gatapedi",
	"पांढरसडा": "Pandharsada",
	"फाशीटोला": "Fashitola",
	"कन्‍हाळगांव": "Kanhalgaon",
	"दुसानटोला": "Dusantola",
	"मोहली टोला": "Mohli Tola",
	"भुरानटोला": "Bhurantola",
	"मिचगांव बु": "Michgaon Bu",
	"गुजनवाडी": "Gujanwadi",
	"मासरगाटा": "Masargata",
	"बोरी": "Bori",
	"निमनवाडा": "Nimnawada",
	"मिचटोला": "Michtola",
	"सालईटोला": "Salaaitola",
	"सिंगापूर": "Singapur",
	"काकडयेली": "Kakadyeli",
	"लेखा": "Lekha",
	"दुधमाळा": "Dudhamala",
	"मोहली": "Mohli Tola",
	"मेंढाटोला": "Mendha",
	"गट्टेपायली": "Gattepayli",
	"होरेकसा": "Horeksa",
	"महावाडा गिरोला": "Mahawada",
	"गिरोला": "Girola",
	"उदेगांव": "Udegaon",
	"परसवाडी": "Parsawadi",
	"मेंढा": "Mendha",
	"येरंडी": "Yerandi",
	"कुसुमटोला": "Kusumtola",
	"रेंगाटोला": "Rengatola",
	"टविटोला": "Tavitola",
	"गट्टानेली": "Gattanelli",
	"मुंजालगोंदी": "Munjalgondi",
	"माळंदा": "Malanda",
	"पवनी": "Pavni",
	"कोवानटोला": "Kowantola",
	"दराची - चव्‍हेला": "Darachi (Chavhela)",
	"वडगाव चिचोली": "Vadgaon (Chicholi)",
	"वाघभुमी": "Waghbhumi",
	"खरकाडी": "Kharkadi",
	"मरकेगांव तुकुम": "Markegaon (Tukum)",
}

CENSUS_VILLAGE_LIST = [
	'Bhurantola', 'Bori', 'Darachi (Chavhela)', 'Dudhamala', 'Dusantola', 'Fashitola', 'Gatapedi',
	'Gattanelli', 'Gattepayli', 'Girola', 'Gujanwadi', 'Horeksa', 'Kakadyeli', 'Kanhalatola (Salebhatti)',
	'Kanhalgaon', 'Kharkadi', 'Kowantola', 'Kusumtola', 'Lekha', 'Mahawada', 'Malanda', 'Markegaon (Tukum)',
	'Masargata', 'Mendha', 'Michgaon Bu', 'Michtola', 'Mohli Tola', 'Munjalgondi', 'Nimnawada',
	'Pandharsada', 'Parsawadi', 'Pavni', 'Rajoli', 'Rengatola', 'Salaaitola', 'Singapur', 'Tavitola',
	'Tode', 'Udegaon', 'Vadgaon (Chicholi)', 'Waghbhumi', 'Yerandi'
]


def get_census_matches_helper(
	patient_name: str | None,
	village_code: int = 0,
	village_name: str | None = None,
	patient_sex: str | None = None,
	patient_age: int | float = 0
) -> list:
	"""
	Helper function to find Census Family Member records matching given criteria.
	Cross-references MMU patient details with Census Household database.
	"""
	if not patient_name:
		return []

	name_parts = patient_name.strip().split()
	if not name_parts:
		return []

	patient_first = name_parts[0].lower()
	patient_father = name_parts[1].lower() if len(name_parts) > 1 else ""
	patient_last = name_parts[-1].lower() if len(name_parts) > 2 else ""

	# Determine target census village name
	census_vname = MARATHI_TO_CENSUS_VILLAGE.get(village_name, "")
	if not census_vname and village_name:
		for cv in CENSUS_VILLAGE_LIST:
			if cv.lower() in village_name.lower() or village_name.lower() in cv.lower():
				census_vname = cv
				break

	# Fetch candidate members matching first name
	query = """
		SELECT
			cfm.name,
			cfm.identification_number,
			cfm.member_name,
			cfm.age,
			cfm.gender,
			cfm.parent as household,
			ch.village,
			ch.village_number,
			ch.caste_of_head
		FROM `tabCensus Family Member` cfm
		JOIN `tabCensus Household` ch ON cfm.parent = ch.name
		WHERE cfm.member_name LIKE %(name_query)s
	"""
	candidates = frappe.db.sql(query, {"name_query": f"%{patient_first}%"}, as_dict=True)

	p_age = int(patient_age or 0)
	results = []

	for c in candidates:
		m_name = (c.member_name or "").lower()
		m_parts = m_name.split()
		m_first = m_parts[0] if m_parts else ""
		m_father = m_parts[1] if len(m_parts) > 1 else ""
		m_last = m_parts[-1] if len(m_parts) > 2 else ""

		# First name must match
		if not (m_first == patient_first or m_first.startswith(patient_first) or patient_first.startswith(m_first)):
			continue

		score = 0.0

		# Village matching (40 pts)
		same_village = False
		if census_vname and c.village and (census_vname.lower() == c.village.lower() or census_vname.lower() in c.village.lower() or c.village.lower() in census_vname.lower()):
			same_village = True
			score += 40.0
		elif not census_vname and village_name and c.village and village_name.lower() in c.village.lower():
			same_village = True
			score += 40.0

		# First name match (20 pts)
		if m_first == patient_first:
			score += 20.0
		else:
			score += 10.0

		# Father/Middle name match (20 pts)
		if patient_father:
			if m_father == patient_father:
				score += 20.0
			elif m_father and (m_father.startswith(patient_father) or patient_father.startswith(m_father)):
				score += 15.0
			elif patient_father in m_name:
				score += 10.0

		# Last name match (10 pts)
		if patient_last:
			if m_last == patient_last:
				score += 10.0
			elif patient_last in m_name:
				score += 5.0
		elif not patient_last and patient_father:
			if patient_father in m_parts:
				score += 10.0

		# Age match (10 pts)
		c_age = int(c.age or 0)
		if p_age > 0 and c_age > 0:
			age_diff = abs(p_age - c_age)
			if age_diff == 0:
				score += 10.0
			elif age_diff <= 2:
				score += 8.0
			elif age_diff <= 5:
				score += 5.0

		# Exact match bonus: same village + exact full name
		if same_village and m_name == patient_name.strip().lower():
			score = 100.0

		score = min(100.0, score)

		# Gender display
		gender_display = "Male" if str(c.gender) == "1" else ("Female" if str(c.gender) == "2" else (c.gender or ""))

		id_num = c.identification_number or 1
		member_id = f"{c.household}-{id_num}"

		if score >= 40.0 or same_village:
			results.append({
				"household": c.household,
				"member_id": member_id,
				"identification_number": id_num,
				"member_name": c.member_name,
				"member_first_name": m_first.title(),
				"member_father_name": m_father.title(),
				"age": c.age or 0,
				"gender": gender_display,
				"village": c.village or "",
				"confidence": round(score, 1),
				"caste": c.caste_of_head or "",
			})

	results.sort(key=lambda x: x["confidence"], reverse=True)
	return results


def check_mmu_permission(action: str = "read") -> str | None:
	"""Enforces role-based or DocPerm-based access control for MMU operations. Returns error text if unauthorized."""
	if frappe.session.user == "Guest":
		return _("Authentication required. Please log in.")
	user_roles = frappe.get_roles()
	if "System Manager" in user_roles or frappe.session.user == "Administrator":
		return None
	mmu_roles = ("MMU Admin", "MMU User")
	if any(r in mmu_roles for r in user_roles):
		return None
	if frappe.has_permission("MMU Patient Record", action):
		return None

	action_verb = "view" if action == "read" else ("create or update" if action in ("create", "write") else "delete")
	return _(f"You are not authorized to {action_verb} Mobile Medical Unit (MMU) records. Please contact your system administrator if you require access.")


@frappe.whitelist()
def get_master_data() -> dict:
    """
    Returns all coded master data: areas, villages (per area), diagnoses, medicines, village prefixes.
    Called on page load to populate all dropdowns.
    """
    err = check_mmu_permission("read")
    if err:
        return {"error": err, "areas": [], "villages": {}, "diagnoses": [], "medicines": []}
    villages_out = {}
    for area_code, vlist in VILLAGES.items():
        villages_out[str(area_code)] = [{"code": c, "name": n} for c, n in vlist]

    village_profiles = []
    if frappe.db.exists("DocType", "Village Profile"):
        village_profiles = frappe.get_all(
            "Village Profile",
            fields=["name", "village_name", "village_name_marathi", "taluka", "village_number"],
            order_by="village_name asc",
            limit_page_length=0
        )

    user_roles = frappe.get_roles()
    can_delete = bool(frappe.has_permission("MMU Patient Record", "delete") or "MMU Admin" in user_roles or "System Manager" in user_roles)

    return {
        "areas": AREAS,
        "villages": villages_out,
        "village_profiles": village_profiles,
        "village_prefixes": {str(k): v for k, v in VILLAGE_PREFIXES.items()},
        "diagnoses": [{"code": c, "name": n} for c, n in DIAGNOSES],
        "medicines": [{"code": c, "name": n} for c, n in MEDICINES],
        "referral_options": REFERRAL_OPTIONS,
        "user_roles": user_roles,
        "can_delete": can_delete,
    }


@frappe.whitelist()
def get_next_patient_id(village_code: int = 0, village_name: str | None = None) -> dict:
    """
    Generates the next sequential Patient Unique ID based on the village prefix format:
    {VILLAGE_PREFIX}/{SEQ:02d} (e.g. KEH/01, DUR/236, BOT/17, etc.)
    """
    prefix = ""
    v_code = int(village_code or 0)
    if v_code and v_code in VILLAGE_PREFIXES:
        prefix = VILLAGE_PREFIXES[v_code]
    elif village_name:
        if village_name in VILLAGE_NAME_TO_CODE:
            code = VILLAGE_NAME_TO_CODE[village_name]
            prefix = VILLAGE_PREFIXES.get(code, "")
        if not prefix:
            for vc, pfx in VILLAGE_PREFIXES.items():
                if str(vc) in village_name or pfx in village_name:
                    prefix = pfx
                    break

    if not prefix:
        prefix = "PAT"

    records = frappe.db.sql("""
        SELECT patient_unique_id
        FROM `tabMMU Patient Record`
        WHERE patient_unique_id LIKE %s
    """, (f"{prefix}/%",), as_dict=True)

    max_seq = 0
    for r in records:
        pid = (r.patient_unique_id or "").strip()
        if "/" in pid:
            part = pid.split("/")[-1].strip()
            digits = "".join(ch for ch in part if ch.isdigit())
            if digits:
                val = int(digits)
                if val > max_seq:
                    max_seq = val

    next_seq = max_seq + 1
    seq_str = f"{next_seq:02d}"
    next_id = f"{prefix}/{seq_str}"

    return {
        "prefix": prefix,
        "next_seq": next_seq,
        "next_id": next_id
    }


@frappe.whitelist()
def get_patient_details(patient_id: str, date_of_visit: str | None = None) -> dict:
    """
    Fetches patient details (name, sex, village, area) and calculates age
    at the time of the date_of_visit.
    """
    err = check_mmu_permission("read")
    if err:
        return {"error": err}
    if not frappe.db.exists("Patient", patient_id):
        return {"error": _("Patient not found")}

    patient = frappe.get_doc("Patient", patient_id)

    dob = patient.dob
    age_days = 0
    age_months = 0
    age_years = 0
    total_age = 0.0

    if dob:
        if isinstance(dob, str):
            dob = datetime.datetime.strptime(dob, "%Y-%m-%d").date()

        visit_date = datetime.date.today()
        if date_of_visit:
            try:
                visit_date = datetime.datetime.strptime(date_of_visit, "%Y-%m-%d").date()
            except ValueError:
                pass

        if visit_date > dob:
            diff = relativedelta(visit_date, dob)
            age_years = diff.years
            age_months = diff.months
            age_days = diff.days

            total_age = age_years + (age_months / 12.0) + (age_days / 365.25)
            total_age = round(total_age, 2)

    patient_village = patient.custom_village or ""
    patient_area = patient.custom_tehsil or ""

    return {
        "patient_name": patient.patient_name,
        "patient_sex": patient.sex,
        "village_name": patient_village,
        "area_name": patient_area,
        "age_days": age_days,
        "age_months": age_months,
        "age_years": age_years,
        "total_age": total_age,
    }


@frappe.whitelist()
def search_patient_records(query: str) -> list:
    """
    Searches MMU Patient Records.
    """
    err = check_mmu_permission("read")
    if err or not query:
        return []

    records = frappe.db.sql("""
        SELECT name, patient_unique_id, patient_name, date_of_visit, area_name, village_name
        FROM `tabMMU Patient Record`
        WHERE name LIKE %s
           OR patient_unique_id LIKE %s
           OR patient_name LIKE %s
           OR area_name LIKE %s
           OR village_name LIKE %s
        ORDER BY date_of_visit DESC
        LIMIT 20
    """, (f"%{query}%",) * 5, as_dict=True)

    return records


@frappe.whitelist()
def get_portal_mmu_records(
    search: str | None = None,
    area_name: str | None = None,
    village_name: str | None = None,
    patient_sex: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Whitelisted API for portal to fetch MMU Patient Records with filters and pagination.
    """
    err = check_mmu_permission("read")
    if err:
        return {"error": err, "records": [], "total_count": 0}
    page = int(page or 1)
    page_size = int(page_size or 50)
    limit_start = (page - 1) * page_size

    conditions = []
    values = {}

    if search and search.strip():
        conditions.append("(patient_name LIKE %(search)s OR patient_unique_id LIKE %(search)s OR name LIKE %(search)s)")
        values["search"] = f"%{search.strip()}%"

    if area_name and area_name.strip():
        conditions.append("area_name = %(area_name)s")
        values["area_name"] = area_name.strip()

    if village_name and village_name.strip():
        conditions.append("village_name = %(village_name)s")
        values["village_name"] = village_name.strip()

    if patient_sex and patient_sex.strip():
        conditions.append("patient_sex = %(patient_sex)s")
        values["patient_sex"] = patient_sex.strip()

    if start_date and start_date.strip():
        conditions.append("date_of_visit >= %(start_date)s")
        values["start_date"] = start_date.strip()

    if end_date and end_date.strip():
        conditions.append("date_of_visit <= %(end_date)s")
        values["end_date"] = end_date.strip()

    where_clause = " AND ".join(conditions) if conditions else "1=1"

    total_count = frappe.db.sql(f"""
        SELECT COUNT(*) FROM `tabMMU Patient Record` WHERE {where_clause}
    """, values)[0][0]

    records = frappe.db.sql(f"""
        SELECT
            name, date_of_visit, patient_unique_id, patient_name,
            patient_sex, total_age, age_years, age_months, age_days,
            area_name, village_name,
            diagnosis_1, diagnosis_2, diagnosis_3, diagnosis_4, diagnosis_5, diagnosis_6,
            dental_diagnosis, dental_diagnosis_2,
            patient_referred, patient_referred_where, patient_referred_by_doctor,
            patient_newly_diag, followup_hypertension, followup_diabetes, followup_chronic_disease,
            census_match, matched_member_name, matched_member_age, match_confidence, match_status,
            creation
        FROM `tabMMU Patient Record`
        WHERE {where_clause}
        ORDER BY date_of_visit DESC, creation DESC
        LIMIT {limit_start}, {page_size}
    """, values, as_dict=True)

    for r in records:
        if r.get("date_of_visit"):
            r["date_of_visit"] = str(r["date_of_visit"])
        if r.get("creation"):
            r["creation"] = str(r["creation"])

    return {
        "records": records,
        "total": total_count,
        "page": page,
        "page_size": page_size,
    }


@frappe.whitelist()
def get_record_details(record_name: str) -> dict:
    """
    Loads details of a specific MMU Patient Record, including child table medicines.
    """
    err = check_mmu_permission("read")
    if err:
        return {"error": err}
    if not frappe.db.exists("MMU Patient Record", record_name):
        return {"error": _("Record not found")}

    doc = frappe.get_doc("MMU Patient Record", record_name)
    doc_dict = doc.as_dict()
    doc_dict["medicines"] = [m.as_dict() for m in doc.medicines]
    return doc_dict


@frappe.whitelist()
def save_patient_record(data: str) -> dict:
    """
    Saves (inserts or updates) an MMU Patient Record.
    """
    try:
        frappe.db.sql("""
            UPDATE `tabDocField`
            SET `fieldtype` = 'Data', `options` = NULL
            WHERE `parent` = 'MMU Patient Record' AND `fieldname` = 'patient_unique_id'
        """)
        frappe.db.sql("""
            UPDATE `tabDocField`
            SET `options` = '\nNo\nNot Applicable\nSEARCH\nGovt. Hospital Gadchiroli\nOther Govt. Hospital\nPrivate Gadchiroli hospital\nOther Private Hospital\nSEARCH Surgery'
            WHERE `parent` = 'MMU Patient Record' AND `fieldname` = 'patient_referred'
        """)
        frappe.db.commit()
        frappe.clear_cache(doctype="MMU Patient Record")
    except Exception:
        pass

    if isinstance(data, str):
        data = json.loads(data)

    record_name = data.get("name")
    err = check_mmu_permission("write" if record_name else "create")
    if err:
        return {"error": err, "message": err}

    patient_uid = (data.get("patient_unique_id") or "").strip()
    if not patient_uid and (data.get("village_code") or data.get("village_name")):
        next_info = get_next_patient_id(data.get("village_code"), data.get("village_name"))
        patient_uid = next_info.get("next_id") or ""

    ref_val = (data.get("patient_referred") or "").strip()

    member_id = data.get("census_member_id")
    if not member_id and data.get("census_match") and data.get("matched_member_name"):
        member = frappe.db.get_value(
            "Census Family Member",
            {"parent": data.get("census_match"), "member_name": data.get("matched_member_name")},
            ["identification_number"],
            as_dict=True
        )
        id_num = member.identification_number if member and member.identification_number else 1
        member_id = f"{data.get('census_match')}-{id_num}"

    base_fields = {
        "date_of_visit": data.get("date_of_visit"),
        "patient_unique_id": patient_uid,
        "patient_name": data.get("patient_name"),
        "area_name": data.get("area_name"),
        "area_code": data.get("area_code") or 0,
        "village_name": data.get("village_name"),
        "village_code": data.get("village_code") or 0,
        "age_days": data.get("age_days") or 0,
        "age_months": data.get("age_months") or 0,
        "age_years": data.get("age_years") or 0,
        "total_age": data.get("total_age") or 0.0,
        "patient_sex": data.get("patient_sex"),
        "diagnosis_1": data.get("diagnosis_1"),
        "diag_code_1": data.get("diag_code_1") or 0,
        "diagnosis_2": data.get("diagnosis_2"),
        "diag_code_2": data.get("diag_code_2") or 0,
        "diagnosis_3": data.get("diagnosis_3"),
        "diag_code_3": data.get("diag_code_3") or 0,
        "diagnosis_4": data.get("diagnosis_4"),
        "diag_code_4": data.get("diag_code_4") or 0,
        "diagnosis_5": data.get("diagnosis_5"),
        "diag_code_5": data.get("diag_code_5") or 0,
        "diagnosis_6": data.get("diagnosis_6"),
        "diag_code_6": data.get("diag_code_6") or 0,
        "dental_diagnosis": data.get("dental_diagnosis"),
        "diag_code_dental_1": data.get("diag_code_dental_1") or 0,
        "dental_diagnosis_2": data.get("dental_diagnosis_2"),
        "diag_code_dental_2": data.get("diag_code_dental_2") or 0,
        "patient_referred": ref_val,
        "patient_referred_where": data.get("patient_referred_where"),
        "patient_referred_by_doctor": data.get("patient_referred_by_doctor"),
        "patient_newly_diag": data.get("patient_newly_diag"),
        "followup_hypertension": data.get("followup_hypertension"),
        "followup_diabetes": data.get("followup_diabetes"),
        "followup_chronic_disease": data.get("followup_chronic_disease"),
        "census_match": data.get("census_match") or None,
        "census_member_id": member_id or None,
        "matched_member_name": data.get("matched_member_name") or None,
        "matched_member_age": int(data.get("matched_member_age") or 0),
        "match_confidence": float(data.get("match_confidence") or 0.0),
        "match_status": data.get("match_status") or "Unmatched",
    }

    if record_name and frappe.db.exists("MMU Patient Record", record_name):
        doc = frappe.get_doc("MMU Patient Record", record_name)
        doc.flags.ignore_links = True
        doc.update(base_fields)
        doc.set("medicines", [])
        for m in data.get("medicines", []):
            if m.get("medicine") and m.get("medicine") != "Blank":
                doc.append("medicines", {
                    "medicine": m.get("medicine"),
                    "medicine_code": m.get("medicine_code") or 0,
                    "quantity": m.get("quantity") or 0,
                })
        if doc.match_status != "Manually Verified" and not doc.census_match:
            doc.save(ignore_permissions=True)
            doc.match_with_census()
        else:
            doc.save(ignore_permissions=True)
    else:
        doc = frappe.get_doc({"doctype": "MMU Patient Record", **base_fields})
        doc.flags.ignore_links = True
        for m in data.get("medicines", []):
            if m.get("medicine") and m.get("medicine") != "Blank":
                doc.append("medicines", {
                    "medicine": m.get("medicine"),
                    "medicine_code": m.get("medicine_code") or 0,
                    "quantity": m.get("quantity") or 0,
                })
        doc.insert(ignore_permissions=True, ignore_links=True)

    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist()
def delete_patient_record(record_name: str) -> dict:
    """
    Deletes an MMU Patient Record.
    """
    err = check_mmu_permission("delete")
    if err:
        return {"error": err, "message": err}

    if not frappe.db.exists("MMU Patient Record", record_name):
        return {"error": _("Record not found")}

    frappe.delete_doc("MMU Patient Record", record_name, ignore_permissions=True)
    frappe.db.commit()
    return {"status": "success"}


@frappe.whitelist()
def search_census_matches(
	record_name: str | None = None,
	patient_name: str | None = None,
	village_code: int = 0,
	village_name: str | None = None,
	patient_sex: str | None = None,
	age_years: int | float = 0,
	total_age: int | float = 0
) -> list:
	"""
	Whitelisted API to search census matches for an MMU Patient Record.
	Can be called with record_name OR with individual fields from new/edit form.
	"""
	err = check_mmu_permission("read")
	if err:
		return []
	try:
		if record_name and frappe.db.exists("MMU Patient Record", record_name):
			doc = frappe.get_doc("MMU Patient Record", record_name)
			return doc._get_census_matches()

		age = int(age_years or total_age or 0)
		return get_census_matches_helper(
			patient_name=patient_name,
			village_code=village_code,
			village_name=village_name,
			patient_sex=patient_sex,
			patient_age=age
		)
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "MMU search_census_matches Error")
		return []


@frappe.whitelist()
def check_live_census_matches(
	patient_name: str | None = None,
	village_code: int = 0,
	village_name: str | None = None,
	patient_sex: str | None = None,
	patient_age: int = 0
) -> dict:
	"""
	Whitelisted API to check census matches on the fly (before save).
	"""
	err = check_mmu_permission("read")
	if err:
		return {"success": False, "error": err}
	try:
		matches = get_census_matches_helper(
			patient_name=patient_name,
			village_code=int(village_code or 0),
			village_name=village_name,
			patient_sex=patient_sex,
			patient_age=int(patient_age or 0)
		)
		return {
			"success": True,
			"matches": matches,
			"patient_info": {
				"name": patient_name,
				"age": int(patient_age or 0),
				"gender": patient_sex,
				"village_name": village_name,
				"village_code": village_code,
			}
		}
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "MMU check_live_census_matches Error")
		return {"success": False, "error": str(e)}


@frappe.whitelist()
def confirm_census_match(
	record_name: str,
	household: str,
	member_name: str,
	member_age: int | float = 0,
	confidence: float = 100.0,
	member_id: str | None = None
) -> dict:
	"""
	Whitelisted API to confirm a selected census match for an MMU Patient Record.
	Sets match_status to 'Manually Verified' and saves census_member_id.
	"""
	err = check_mmu_permission("write")
	if err:
		return {"success": False, "error": err}
	try:
		doc = frappe.get_doc("MMU Patient Record", record_name)
		if not member_id and household and member_name:
			member = frappe.db.get_value(
				"Census Family Member",
				{"parent": household, "member_name": member_name},
				["identification_number"],
				as_dict=True
			)
			id_num = member.identification_number if member and member.identification_number else 1
			member_id = f"{household}-{id_num}"

		doc.db_set({
			"census_match": household,
			"census_member_id": member_id,
			"matched_member_name": member_name,
			"matched_member_age": int(member_age),
			"match_confidence": float(confidence),
			"match_status": "Manually Verified",
		})
		frappe.db.commit()

		return {
			"success": True,
			"message": f"Census match confirmed for {record_name}",
			"census_member_id": member_id
		}
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "MMU confirm_census_match Error")
		return {"success": False, "error": str(e)}
