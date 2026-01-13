#!/usr/bin/env python3
"""
AGROIA Weed Taxonomy - Phase 2: Data Enrichment
Enriches weed entries with data from EPPO, WeedScience.org, CABI, etc.

Usage:
    python scripts/phase2_enrich.py [--apply-test-batch] [--dry-run]

Output:
    - Updates data/output/chilean_weeds_phase1.json
    - Generates data/output/phase2_session_report.md
"""

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

# =============================================================================
# CONFIGURATION
# =============================================================================

BASE_DIR = Path(__file__).parent.parent
INPUT_FILE = BASE_DIR / "data/output/chilean_weeds_phase1.json"
OUTPUT_FILE = BASE_DIR / "data/output/chilean_weeds_phase1.json"
BACKUP_DIR = BASE_DIR / "data/backups"
LOGS_DIR = BASE_DIR / "logs"

# =============================================================================
# TEST BATCH DATA (5 especies enriquecidas)
# =============================================================================

TEST_BATCH_ENRICHMENTS = {
    "ballica_anual": {
        "eppo_code": "LOLMU",
        "synonyms": ["Ballica italiana", "Raigrás italiano"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "autumn-spring",
        "growth_habit": "tufted",
        "crops_affected": ["trigo", "cebada", "avena"],
        "competition_severity": "very_high",
        "control_difficulty": "very_difficult",
        "preferred_soil": ["franco", "arcilloso"],
        "chilean_regions": ["Ñuble", "Biobío", "Araucanía", "Los Ríos"],
        "resistance_chile": {
            "status": "confirmed",
            "hrac_groups": [1, 2],
            "first_year": 2007,
            "regions": ["Ñuble", "Biobío", "Araucanía", "Los Ríos"],
            "notes": "Resistencia múltiple a ACCasa (Grupo 1) y ALS (Grupo 2). Resistencia cruzada dentro del Grupo 1."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 9],
            "countries": ["Brasil", "Argentina", "USA", "Australia", "Italia"],
            "first_year": 1987
        },
        "distinguishing_features": "Hojas verdes brillantes, aurículas pequeñas, lígula blanca translúcida. Espiguillas alternas en el raquis.",
        "confusion_species": ["Lolium perenne", "Lolium rigidum", "Lolium temulentum"],
        "image_url": "https://gd.eppo.int/taxon/LOLMU/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/LOLMU"},
            "resistance_chile": {"name": "WeedScience.org - Chile Case", "url": "https://www.weedscience.org/Details/Case.aspx?ResistID=5445"},
            "biology": {"name": "CABI Compendium", "url": "https://www.cabi.org/isc/datasheet/31165"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "avenilla": {
        "eppo_code": "AVEFA",
        "synonyms": ["Avena loca", "Avena silvestre", "Ballueca"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 9,
        "emergence_period": "autumn-spring",
        "growth_habit": "erect",
        "crops_affected": ["trigo", "cebada", "avena", "lentejas"],
        "competition_severity": "very_high",
        "control_difficulty": "very_difficult",
        "preferred_soil": ["franco", "fértil"],
        "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
        "resistance_chile": {
            "status": "confirmed",
            "hrac_groups": [1, 2],
            "first_year": 2005,
            "regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
            "notes": "Primera resistencia gramínea documentada en Chile. Mutación Asp2078Gly detectada. Investigación de INIA Carillanca."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2],
            "countries": ["Australia", "Canadá", "USA", "México", "Francia", "UK"],
            "first_year": 1984
        },
        "distinguishing_features": "Espiguillas grandes péndulas con aristas largas retorcidas. Glumas con 7-11 nervios. Cicatriz basal ovalada.",
        "confusion_species": ["Avena sterilis", "Avena ludoviciana", "Avena sativa"],
        "image_url": "https://gd.eppo.int/taxon/AVEFA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/AVEFA"},
            "resistance_chile": {"name": "Cruz-Hipolito et al. 2011", "url": "https://pubs.acs.org/doi/abs/10.1021/jf201074k"},
            "resistance_global": {"name": "WeedScience.org", "url": "https://www.weedscience.org/Details/Case.aspx?ResistID=5341"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "hualcacho": {
        "eppo_code": "ECHCG",
        "synonyms": ["Pata de gallo", "Capín", "Cola de zorro"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 7,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["arroz", "maíz"],
        "competition_severity": "very_high",
        "control_difficulty": "difficult",
        "preferred_soil": ["húmedo", "inundado", "arcilloso"],
        "chilean_regions": ["Maule", "Ñuble"],
        "resistance_chile": {
            "status": "confirmed",
            "hrac_groups": [2, 7],
            "first_year": 2012,
            "regions": ["Maule", "Ñuble"],
            "notes": "Resistencia a ALS (Grupo 2) y propanil (Grupo 7) en sistemas arroceros."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 4, 7, 9],
            "countries": ["USA", "Brasil", "Italia", "Corea del Sur", "China", "España"],
            "first_year": 1993
        },
        "distinguishing_features": "Tallos gruesos erectos, vainas glabras, panículas densas verde-purpúreas. Sin lígula.",
        "confusion_species": ["Echinochloa colona", "Echinochloa oryzoides"],
        "image_url": "https://gd.eppo.int/taxon/ECHCG/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/ECHCG"},
            "resistance_chile": {"name": "known_resistance_chile.json", "url": None},
            "resistance_global": {"name": "Damalas 2023", "url": "https://onlinelibrary.wiley.com/doi/full/10.1111/wbm.12262"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "bledo": {
        "eppo_code": "AMACH",
        "synonyms": ["Amaranto", "Yuyo colorado", "Ataco"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 10,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["maíz", "soja", "hortalizas", "frutales"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["fértil", "nitrogenado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Ñuble", "Biobío"],
        "resistance_chile": {
            "status": "suspected",
            "hrac_groups": [2, 5],
            "first_year": None,
            "regions": [],
            "notes": "No confirmada en Chile. Alta probabilidad por presencia en países vecinos. Monitorear cultivos de verano."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 5, 9],
            "countries": ["Argentina", "Brasil", "Paraguay", "Sudáfrica", "USA"],
            "first_year": 1993
        },
        "distinguishing_features": "Planta erecta hasta 2 m, tallos rojizos, hojas ovadas. Inflorescencia terminal densa. Semillas negras brillantes.",
        "confusion_species": ["Amaranthus retroflexus", "Amaranthus powellii", "Amaranthus palmeri"],
        "image_url": "https://gd.eppo.int/taxon/AMACH/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/AMACH"},
            "resistance_global": {"name": "WeedScience.org - Argentina", "url": "https://www.weedscience.org/Details/Case.aspx?ResistID=9948"},
            "resistance_mechanism": {"name": "Brunharo et al. 2020", "url": "https://www.nature.com/articles/s41598-020-74430-0"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    "coniza": {
        "eppo_code": "ERIBO",
        "synonyms": ["Erigeron bonariensis", "Rama negra", "Cola de caballo"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "autumn-spring",
        "growth_habit": "rosette",
        "crops_affected": ["viñas", "frutales", "soja", "barbechos"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["arenoso", "bien drenado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"],
        "resistance_chile": {
            "status": "suspected",
            "hrac_groups": [9],
            "first_year": None,
            "regions": [],
            "notes": "No confirmada en Chile. Alto riesgo en huertos y viñedos con uso frecuente de glifosato. Monitorear siembra directa."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 9],
            "countries": ["Brasil", "Argentina", "Uruguay", "Paraguay", "Sudáfrica", "España", "Israel"],
            "first_year": 2003
        },
        "distinguishing_features": "Roseta basal, tallo erecto ramificado con pubescencia grisácea. Capítulos pequeños con vilano blanco.",
        "confusion_species": ["Conyza canadensis", "Conyza sumatrensis"],
        "image_url": "https://gd.eppo.int/taxon/ERIBO/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/ERIBO"},
            "resistance_global": {"name": "Uruguay 2024 - Agronomy", "url": "https://www.mdpi.com/2073-4395/14/1/79"},
            "resistance_brazil": {"name": "Vargas et al.", "url": "https://awsjournal.org/article/resistance-to-glyphosate-in-conyza-bonariensis-and-conyza-canadensis-biotypes-in-rio-grande-do-sul-brazil/"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    }
}

# Also map by scientific name for flexibility
SCIENTIFIC_NAME_MAP = {
    "Lolium multiflorum": "ballica_anual",
    "Avena fatua": "avenilla",
    "Echinochloa crus-galli": "hualcacho",
    "Amaranthus hybridus": "bledo",
    "Conyza bonariensis": "coniza"
}

# =============================================================================
# QUEUE A DATA (37 especies restantes de alta prioridad)
# =============================================================================

QUEUE_A_ENRICHMENTS = {
    # ---------- AMARANTHUS ----------
    "amaranthus_deflexus": {
        "eppo_code": "AMADE",
        "synonyms": ["Bledo rastrero"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "prostrate",
        "crops_affected": ["hortalizas", "frutales", "viñas"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["fértil", "húmedo"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Género con alto riesgo global."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Planta postrada, tallos rojizos. Hojas pequeñas ovadas. Originario de Sudamérica.",
        "confusion_species": ["Amaranthus hybridus", "Amaranthus viridis"],
        "image_url": "https://gd.eppo.int/taxon/AMADE/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/AMADE"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "amaranthus_retroflexus": {
        "eppo_code": "AMARE",
        "synonyms": ["Bledo", "Quelite", "Yuyo colorado"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 20,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["maíz", "soja", "papa", "remolacha", "hortalizas"],
        "competition_severity": "very_high",
        "control_difficulty": "difficult",
        "preferred_soil": ["fértil", "nitrogenado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia confirmada en Chile. Alto riesgo: resistencia múltiple documentada en Brasil y China."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 5, 14],
            "countries": ["China", "Brasil", "USA", "Israel", "Rep. Checa"],
            "first_year": 1973
        },
        "distinguishing_features": "Planta erecta hasta 2m, tallo pubescente rojizo. Primera resistencia a PSII (atrazina) documentada en el mundo (Austria, 1973).",
        "confusion_species": ["Amaranthus hybridus", "Amaranthus powellii"],
        "image_url": "https://gd.eppo.int/taxon/AMARE/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/AMARE"},
            "resistance_global": {"name": "WeedScience.org", "url": "https://weedscience.org/Pages/Case.aspx?ResistID=16078"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "amaranthus_viridis": {
        "eppo_code": "AMAVI",
        "synonyms": ["Bledo verde", "Amaranto verde"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 10,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["algodón", "cítricos", "soja", "hortalizas"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["fértil", "húmedo"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Resistencia a glifosato confirmada en Brasil (cítricos)."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 9],
            "countries": ["Brasil"],
            "first_year": 2015
        },
        "distinguishing_features": "Planta verde erecta, menos robusta que A. retroflexus. Nativo de América Central y del Sur.",
        "confusion_species": ["Amaranthus hybridus", "Amaranthus deflexus"],
        "image_url": "https://gd.eppo.int/taxon/AMAVI/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/AMAVI"},
            "resistance_global": {"name": "WeedScience.org - Brazil", "url": "https://www.weedscience.org/Details/case.aspx?ResistID=5735"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- AVENA ----------
    "teatina": {
        "eppo_code": "AVEBA",
        "synonyms": ["Avena barbada", "Avena silvestre"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn-winter",
        "growth_habit": "erect",
        "crops_affected": ["trigo", "cebada", "pasturas"],
        "competition_severity": "high",
        "control_difficulty": "moderate",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. ACCase resistencia reportada en Australia."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2],
            "countries": ["Australia"],
            "first_year": 2005
        },
        "distinguishing_features": "Similar a Avena fatua pero con aristas más largas. Tetraploide. Nativo del Mediterráneo.",
        "confusion_species": ["Avena fatua", "Avena sterilis"],
        "image_url": "https://gd.eppo.int/taxon/AVEBA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/AVEBA"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- BROMUS ----------
    "bromo": {
        "eppo_code": "1BRONG",
        "synonyms": ["Bromo", "Bromus"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "autumn",
        "growth_habit": "erect",
        "crops_affected": ["trigo", "cebada", "cereales"],
        "competition_severity": "high",
        "control_difficulty": "moderate",
        "preferred_soil": ["variado"],
        "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. 40 casos globales en 11 países."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 5, 9, 15, 27],
            "countries": ["USA", "Canadá", "Australia", "España", "Argentina"],
            "first_year": 1987
        },
        "distinguishing_features": "Género con múltiples especies. Espiguillas comprimidas lateralmente. Resistencia a glifosato en B. catharticus.",
        "confusion_species": ["Lolium spp.", "Vulpia spp."],
        "image_url": "https://gd.eppo.int/taxon/1BRONG/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1BRONG"},
            "resistance_global": {"name": "Ribeiro et al. 2023", "url": "https://www.cambridge.org/core/journals/weed-science/article/herbicide-resistance-in-bromus-spp-a-global-review/4ABE67FF4EBB291A729688E68C419053"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    # ---------- CHENOPODIUM ----------
    "quinguilla": {
        "eppo_code": "CHEAL",
        "synonyms": ["Quinhuilla", "Cenizo", "Quingüilla"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 30,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["remolacha", "papa", "maíz", "hortalizas", "leguminosas"],
        "competition_severity": "very_high",
        "control_difficulty": "difficult",
        "preferred_soil": ["fértil", "nitrogenado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Una de las malezas con más casos de resistencia global."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 5, 14],
            "countries": ["Alemania", "USA", "Canadá", "Australia", "China", "Rep. Checa"],
            "first_year": 1973
        },
        "distinguishing_features": "Hojas con envés farinoso blanco característico. Semillas muy persistentes (>30 años).",
        "confusion_species": ["Chenopodium murale", "Dysphania ambrosioides"],
        "image_url": "https://gd.eppo.int/taxon/CHEAL/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/CHEAL"},
            "resistance_global": {"name": "WeedScience.org", "url": "http://www.weedscience.org/Details/Case.aspx?ResistID=542"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "chenopodium_ambrosioides": {
        "eppo_code": "CHEAM",
        "synonyms": ["Paico", "Epazote", "Dysphania ambrosioides"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["hortalizas", "frutales"],
        "competition_severity": "medium",
        "control_difficulty": "easy",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Planta aromática nativa de América, uso medicinal tradicional."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Planta aromática fuerte. Nombre actual: Dysphania ambrosioides. Aceite esencial con propiedades antihelmínticas.",
        "confusion_species": ["Chenopodium album", "Dysphania multifida"],
        "image_url": "https://gd.eppo.int/taxon/CHEAM/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/CHEAM"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "chenopodium_multifidum": {
        "eppo_code": "DYAMU",
        "synonyms": ["Paico hembra", "Dysphania multifida"],
        "life_cycle": "perennial",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "spring",
        "growth_habit": "prostrate",
        "crops_affected": ["hortalizas"],
        "competition_severity": "low",
        "control_difficulty": "easy",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Nativa de Sudamérica."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Hojas profundamente pinnatífidas con lóbulos lineares. Perenne postrada.",
        "confusion_species": ["Dysphania ambrosioides"],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "GBIF", "url": "https://www.gbif.org/species/5568361"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    # ---------- CONYZA ----------
    "conyza_canadensis": {
        "eppo_code": "ERICA",
        "synonyms": ["Erigeron canadensis", "Cola de caballo", "Hierba carnicera"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "autumn-spring",
        "growth_habit": "rosette",
        "crops_affected": ["soja", "viñas", "frutales", "barbechos"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["arenoso", "bien drenado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Valparaíso"],
        "resistance_chile": {
            "status": "suspected",
            "hrac_groups": [9],
            "first_year": None,
            "regions": [],
            "notes": "No confirmada en Chile. Primera maleza de hoja ancha con resistencia a glifosato en el mundo (Delaware, 2000)."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 5, 9, 22],
            "countries": ["USA", "Brasil", "España", "China", "México", "Canadá"],
            "first_year": 2000
        },
        "distinguishing_features": "Roseta basal, tallo único erecto muy ramificado arriba. Capítulos numerosos pequeños.",
        "confusion_species": ["Conyza bonariensis", "Conyza sumatrensis"],
        "image_url": "https://gd.eppo.int/taxon/ERICA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/ERICA"},
            "resistance_global": {"name": "WeedScience.org", "url": "https://www.nature.com/articles/s41598-020-64458-7"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "conyza_floribunda": {
        "eppo_code": "ERIFL",
        "synonyms": ["Erigeron floribundus", "Coniza"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 2,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["barbechos", "frutales"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Nativa de México, Centroamérica y Sudamérica."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Similar a otras Conyza, inflorescencia más abundante.",
        "confusion_species": ["Conyza bonariensis", "Conyza canadensis"],
        "image_url": "https://gd.eppo.int/taxon/ERIFL/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/ERIFL"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- CYNODON ----------
    "chepica": {
        "eppo_code": "CYNDA",
        "synonyms": ["Grama", "Bermuda grass", "Pasto bermuda"],
        "life_cycle": "perennial",
        "reproduction": "both",
        "seed_longevity_years": 2,
        "emergence_period": "spring",
        "growth_habit": "prostrate",
        "crops_affected": ["viñas", "frutales", "hortalizas", "céspedes"],
        "competition_severity": "very_high",
        "control_difficulty": "very_difficult",
        "preferred_soil": ["variado", "bien drenado"],
        "chilean_regions": ["Arica", "Tarapacá", "Atacama", "Coquimbo", "Valparaíso", "Metropolitana", "O'Higgins"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Tolerancia natural alta a varios herbicidas."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2],
            "countries": ["USA", "Australia"],
            "first_year": 1998
        },
        "distinguishing_features": "Forma estolones y rizomas extensivos. Una de las peores malezas perennes del mundo. Muy difícil de erradicar.",
        "confusion_species": ["Paspalum distichum", "Digitaria spp."],
        "image_url": "https://gd.eppo.int/taxon/CYNDA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/CYNDA"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- DIGITARIA ----------
    "pata_de_gallina": {
        "eppo_code": "DIGSA",
        "synonyms": ["Pasto cuaresma", "Digitaria", "Guardarocío"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "spring",
        "growth_habit": "prostrate",
        "crops_affected": ["maíz", "soja", "algodón", "hortalizas", "céspedes"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["arenoso", "bien drenado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Valparaíso"],
        "resistance_chile": {
            "status": "suspected",
            "hrac_groups": [1],
            "first_year": None,
            "regions": [],
            "notes": "No confirmada en Chile. Reportada en países vecinos. 15 casos globales documentados."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 5, 9],
            "countries": ["USA", "Canadá", "Francia", "China", "España"],
            "first_year": 1991
        },
        "distinguishing_features": "Planta postrada con inflorescencias digitadas. Primer caso global de amplificación génica de EPSPS (glifosato).",
        "confusion_species": ["Digitaria horizontalis", "Eleusine indica"],
        "image_url": "https://gd.eppo.int/taxon/DIGSA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/DIGSA"},
            "resistance_global": {"name": "WeedScience.org", "url": "https://weedscience.org/Details/Case.aspx?ResistID=23239"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- ELEUSINE ----------
    "eleusine_indica": {
        "eppo_code": "ELEIN",
        "synonyms": ["Pata de gallina", "Grama de caballo", "Goosegrass"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "tufted",
        "crops_affected": ["arroz", "maíz", "algodón", "hortalizas", "céspedes"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["compactado", "variado"],
        "chilean_regions": ["Metropolitana", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Resistencia múltiple a 8 MOAs documentada globalmente."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 3, 5, 7, 9, 10, 14],
            "countries": ["Malasia", "USA", "Brasil", "China", "Italia", "Filipinas"],
            "first_year": 1985
        },
        "distinguishing_features": "Inflorescencia digitada con 2-10 espigas. Alta variación en EPSPS (amplificación génica hasta 62x).",
        "confusion_species": ["Digitaria sanguinalis", "Eleusine tristachya"],
        "image_url": "https://gd.eppo.int/taxon/ELEIN/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/ELEIN"},
            "resistance_global": {"name": "Nature Communications 2023", "url": "https://www.nature.com/articles/s41467-023-40407-6"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "pasto_alambre": {
        "eppo_code": "1ELUG",
        "synonyms": ["Pasto alambre", "Eleusine"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "spring",
        "growth_habit": "tufted",
        "crops_affected": ["hortalizas", "céspedes"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["compactado"],
        "chilean_regions": ["Metropolitana", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Entrada a nivel de género. Ver E. indica para datos de resistencia."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [9],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Género tropical/subtropical. E. indica es la especie más común.",
        "confusion_species": ["Digitaria spp."],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1ELUG"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    "eleusine_tristachya": {
        "eppo_code": "ELETR",
        "synonyms": ["Pata de gallina de tres espigas"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "spring",
        "growth_habit": "tufted",
        "crops_affected": ["céspedes", "hortalizas"],
        "competition_severity": "low",
        "control_difficulty": "easy",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Metropolitana", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Típicamente 3 espigas (vs 2-10 en E. indica). Menos agresiva.",
        "confusion_species": ["Eleusine indica"],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO", "url": None}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    # ---------- LACTUCA ----------
    "lechuguilla": {
        "eppo_code": "LACSE",
        "synonyms": ["Lechuga silvestre", "Lechuga espinosa"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "spring",
        "growth_habit": "rosette",
        "crops_affected": ["hortalizas", "viñas", "cereales"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["fértil"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2],
            "countries": ["USA", "Francia"],
            "first_year": 2007
        },
        "distinguishing_features": "Hojas con espinas en nervadura central del envés. Ancestro silvestre de lechuga cultivada.",
        "confusion_species": ["Sonchus spp.", "Lactuca sativa"],
        "image_url": "https://gd.eppo.int/taxon/LACSE/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/LACSE"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- LOLIUM ----------
    "ballica_inglesa": {
        "eppo_code": "LOLPE",
        "synonyms": ["Raigrás perenne", "Perennial ryegrass"],
        "life_cycle": "perennial",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn-spring",
        "growth_habit": "tufted",
        "crops_affected": ["trigo", "cebada", "praderas"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["franco", "fértil"],
        "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"],
        "resistance_chile": {
            "status": "confirmed",
            "hrac_groups": [1, 2],
            "first_year": 2010,
            "regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"],
            "notes": "Resistencia a ACCase (Grupo 1) y ALS (Grupo 2) confirmada. Mutación Asp-2078-Gly detectada."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 9],
            "countries": ["Australia", "USA", "Argentina", "Nueva Zelanda"],
            "first_year": 1996
        },
        "distinguishing_features": "Perenne, aurículas pequeñas, espiguillas sésiles alternas. Forraje de alta calidad.",
        "confusion_species": ["Lolium multiflorum", "Lolium rigidum"],
        "image_url": "https://gd.eppo.int/taxon/LOLPE/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/LOLPE"},
            "resistance_chile": {"name": "Frontiers 2020", "url": "https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2020.553948/full"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "ballica_wimera": {
        "eppo_code": "LOLRI",
        "synonyms": ["Raigrás rígido", "Annual ryegrass", "Wimmera ryegrass"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn",
        "growth_habit": "tufted",
        "crops_affected": ["trigo", "cebada", "canola"],
        "competition_severity": "very_high",
        "control_difficulty": "very_difficult",
        "preferred_soil": ["variado"],
        "chilean_regions": ["O'Higgins", "Maule"],
        "resistance_chile": {
            "status": "confirmed",
            "hrac_groups": [1, 2],
            "first_year": 2008,
            "regions": ["O'Higgins", "Maule"],
            "notes": "Resistencia múltiple confirmada. Primera especie con resistencia a glifosato (1996, Australia)."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 3, 5, 9, 12, 15, 22],
            "countries": ["Australia", "España", "Francia", "Italia", "Sudáfrica", "USA", "Brasil"],
            "first_year": 1982
        },
        "distinguishing_features": "Especie más resistente del género. 48 casos de resistencia a 12 MOAs en 12 países.",
        "confusion_species": ["Lolium multiflorum", "Lolium perenne"],
        "image_url": "https://gd.eppo.int/taxon/LOLRI/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/LOLRI"},
            "resistance_chile": {"name": "known_resistance_chile.json", "url": None},
            "resistance_global": {"name": "Frontiers 2020 NTSR Review", "url": "https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2020.609209/full"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "ballica": {
        "eppo_code": "1LOLG",
        "synonyms": ["Ballica", "Raigrás"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn",
        "growth_habit": "tufted",
        "crops_affected": ["cereales"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["variado"],
        "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
        "resistance_chile": {
            "status": "confirmed",
            "hrac_groups": [1, 2],
            "first_year": 1997,
            "regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
            "notes": "Entrada a nivel de género. 19 casos de resistencia en Lolium en Chile."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 9],
            "countries": [],
            "first_year": 1982
        },
        "distinguishing_features": "Género con alta variabilidad. Ver especies individuales para detalles.",
        "confusion_species": [],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1LOLG"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    "cizana": {
        "eppo_code": "LOLTE",
        "synonyms": ["Joyo", "Darnel", "Cizaña"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 3,
        "emergence_period": "autumn",
        "growth_habit": "erect",
        "crops_affected": ["trigo", "cebada", "cereales"],
        "competition_severity": "high",
        "control_difficulty": "moderate",
        "preferred_soil": ["variado"],
        "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Semillas tóxicas por simbiosis fúngica (Neotyphodium)."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Semillas tóxicas para humanos y animales. Históricamente maleza de trigo bíblica.",
        "confusion_species": ["Lolium multiflorum", "Lolium perenne"],
        "image_url": "https://gd.eppo.int/taxon/LOLTE/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/LOLTE"},
            "biology": {"name": "CABI Compendium", "url": "https://www.cabidigitallibrary.org/doi/abs/10.1079/cabicompendium.31169"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- PASPALUM ----------
    "chepica_gigante": {
        "eppo_code": "PASDI",
        "synonyms": ["Pasto miel", "Dallisgrass"],
        "life_cycle": "perennial",
        "reproduction": "both",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "tufted",
        "crops_affected": ["praderas", "céspedes", "frutales"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["húmedo", "fértil"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Macollos densos, inflorescencia con 3-7 racimos. Rizomas cortos.",
        "confusion_species": ["Paspalum distichum", "Cynodon dactylon"],
        "image_url": "https://gd.eppo.int/taxon/PASDI/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/PASDI"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "paspalum_distichum": {
        "eppo_code": "PASDS",
        "synonyms": ["Chépica blanca", "Gramilla blanca", "Knotgrass"],
        "life_cycle": "perennial",
        "reproduction": "both",
        "seed_longevity_years": 3,
        "emergence_period": "spring",
        "growth_habit": "prostrate",
        "crops_affected": ["arroz", "céspedes", "humedales"],
        "competition_severity": "medium",
        "control_difficulty": "difficult",
        "preferred_soil": ["húmedo", "inundado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Estolones largos, 2 racimos típicamente. Común en sitios húmedos.",
        "confusion_species": ["Cynodon dactylon", "Paspalum dilatatum"],
        "image_url": "https://gd.eppo.int/taxon/PASDS/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/PASDS"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- PHALARIS ----------
    "falaris": {
        "eppo_code": "1PHAG",
        "synonyms": ["Alpiste", "Canarygrass"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn",
        "growth_habit": "erect",
        "crops_affected": ["cereales", "leguminosas"],
        "competition_severity": "high",
        "control_difficulty": "moderate",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2],
            "countries": ["Australia", "Israel"],
            "first_year": 1997
        },
        "distinguishing_features": "Inflorescencia en panícula compacta. P. minor y P. paradoxa son las especies problema.",
        "confusion_species": ["Phalaris minor", "Phalaris paradoxa"],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1PHAG"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    # ---------- POA ----------
    "pasto_piojillo": {
        "eppo_code": "POAAN",
        "synonyms": ["Poa anual", "Annual bluegrass"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn-winter",
        "growth_habit": "tufted",
        "crops_affected": ["céspedes", "hortalizas", "viveros"],
        "competition_severity": "medium",
        "control_difficulty": "difficult",
        "preferred_soil": ["húmedo", "compactado"],
        "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule", "Biobío", "Araucanía"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Muy problemática en céspedes golf."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 3, 5, 9],
            "countries": ["USA", "UK", "Australia", "Japón", "Canadá"],
            "first_year": 1980
        },
        "distinguishing_features": "Planta pequeña, florece todo el año. Muy prolífica. Principal maleza de céspedes en el mundo.",
        "confusion_species": ["Poa pratensis", "Poa trivialis"],
        "image_url": "https://gd.eppo.int/taxon/POAAN/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/POAAN"},
            "resistance_global": {"name": "ResistPoa.org", "url": "http://resistpoa.org/"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "poa": {
        "eppo_code": "POAAN",
        "synonyms": ["Poa anual"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn-winter",
        "growth_habit": "tufted",
        "crops_affected": ["céspedes"],
        "competition_severity": "medium",
        "control_difficulty": "difficult",
        "preferred_soil": ["húmedo"],
        "chilean_regions": ["Valparaíso", "Metropolitana"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Entrada duplicada. Ver pasto_piojillo."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 9],
            "countries": [],
            "first_year": 1980
        },
        "distinguishing_features": "Ver pasto_piojillo para información completa.",
        "confusion_species": [],
        "image_url": "https://gd.eppo.int/taxon/POAAN/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/POAAN"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    # ---------- RAPHANUS ----------
    "rabano_silvestre": {
        "eppo_code": "RAPRA",
        "synonyms": ["Rábano silvestre", "Wild radish"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 10,
        "emergence_period": "autumn-spring",
        "growth_habit": "rosette",
        "crops_affected": ["canola", "trigo", "cebada", "leguminosas"],
        "competition_severity": "very_high",
        "control_difficulty": "difficult",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Araucanía", "Los Ríos"],
        "resistance_chile": {
            "status": "confirmed",
            "hrac_groups": [2],
            "first_year": 2015,
            "regions": ["Araucanía"],
            "notes": "Resistencia a inhibidores ALS confirmada en Chile, Brasil y Argentina."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 4, 5, 9],
            "countries": ["Australia", "Brasil", "Argentina", "Chile", "Sudáfrica"],
            "first_year": 1996
        },
        "distinguishing_features": "Flores blancas a amarillas con venas violetas. Silicuas articuladas.",
        "confusion_species": ["Raphanus sativus", "Sinapis arvensis"],
        "image_url": "https://gd.eppo.int/taxon/RAPRA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/RAPRA"},
            "resistance_chile": {"name": "known_resistance_chile.json", "url": None}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "rabano": {
        "eppo_code": "RAPSA",
        "synonyms": ["Rábano cimarrón", "Rábano asilvestrado"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn-spring",
        "growth_habit": "rosette",
        "crops_affected": ["canola", "hortalizas"],
        "competition_severity": "high",
        "control_difficulty": "moderate",
        "preferred_soil": ["fértil"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2],
            "countries": ["Argentina", "Brasil"],
            "first_year": 2013
        },
        "distinguishing_features": "Escape de cultivo, similar a R. raphanistrum. Raíz engrosada variable.",
        "confusion_species": ["Raphanus raphanistrum"],
        "image_url": "https://gd.eppo.int/taxon/RAPSA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/RAPSA"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- SENECIO ----------
    "senecio": {
        "eppo_code": "1SENG",
        "synonyms": ["Senecio", "Hierba cana"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn-spring",
        "growth_habit": "erect",
        "crops_affected": ["hortalizas", "viñas"],
        "competition_severity": "medium",
        "control_difficulty": "easy",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Metropolitana", "Valparaíso", "O'Higgins"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Género grande, S. vulgaris es la especie maleza principal."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [5],
            "countries": ["UK", "Francia", "Bélgica"],
            "first_year": 1978
        },
        "distinguishing_features": "Capítulos amarillos pequeños. Algunas especies con alcaloides tóxicos.",
        "confusion_species": ["Senecio vulgaris"],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1SENG"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    "hierba_cana": {
        "eppo_code": "SENVU",
        "synonyms": ["Senecio común", "Common groundsel"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 10,
        "emergence_period": "year-round",
        "growth_habit": "erect",
        "crops_affected": ["hortalizas", "viveros", "viñas"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["fértil", "nitrogenado"],
        "chilean_regions": ["Metropolitana", "Valparaíso", "O'Higgins", "Biobío"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 5],
            "countries": ["UK", "Francia", "Bélgica", "USA"],
            "first_year": 1978
        },
        "distinguishing_features": "Capítulos sin lígulas (tubulares). Florece todo el año. Múltiples generaciones/año.",
        "confusion_species": ["Senecio spp."],
        "image_url": "https://gd.eppo.int/taxon/SENVU/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/SENVU"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- SETARIA ----------
    "setaria_glauca": {
        "eppo_code": "SETLU",
        "synonyms": ["Setaria pumila", "Cola de zorro amarilla", "Yellow foxtail"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 10,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["maíz", "soja", "hortalizas"],
        "competition_severity": "high",
        "control_difficulty": "moderate",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Nombre actual: Setaria pumila."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 3, 5],
            "countries": ["USA", "España"],
            "first_year": 1984
        },
        "distinguishing_features": "Panículas con setas amarillentas. Menos agresiva que S. viridis.",
        "confusion_species": ["Setaria viridis", "Setaria verticillata"],
        "image_url": "https://gd.eppo.int/taxon/SETLU/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/SETLU"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "setaria_parviflora": {
        "eppo_code": "SETGE",
        "synonyms": ["Cola de zorro", "Knotroot foxtail"],
        "life_cycle": "perennial",
        "reproduction": "both",
        "seed_longevity_years": 3,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["praderas", "céspedes"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["húmedo"],
        "chilean_regions": ["Metropolitana", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Perenne con rizomas cortos. Antes S. geniculata.",
        "confusion_species": ["Setaria viridis"],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO", "url": "https://gd.eppo.int/taxon/SETGE"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    "pegapega": {
        "eppo_code": "SETVE",
        "synonyms": ["Pegapega", "Cola de zorro adherente", "Bristly foxtail"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["maíz", "hortalizas", "viñas"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["fértil"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Valparaíso"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [5],
            "countries": ["España"],
            "first_year": 1991
        },
        "distinguishing_features": "Setas retrorsis (hacia abajo) que se adhieren. Espiga cilíndrica.",
        "confusion_species": ["Setaria viridis", "Setaria pumila"],
        "image_url": "https://gd.eppo.int/taxon/SETVE/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/SETVE"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "setaria_viridis": {
        "eppo_code": "SETVI",
        "synonyms": ["Cola de zorro verde", "Green foxtail"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 10,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["maíz", "soja", "cereales", "hortalizas"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["fértil"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Múltiple resistencia en Canadá."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 3, 5],
            "countries": ["Canadá", "USA", "España", "Francia"],
            "first_year": 1984
        },
        "distinguishing_features": "Setas verdes (vs amarillas en S. pumila). Modelo genético para gramíneas C4.",
        "confusion_species": ["Setaria pumila", "Setaria verticillata"],
        "image_url": "https://gd.eppo.int/taxon/SETVI/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/SETVI"},
            "resistance_global": {"name": "WeedScience.org - Canada", "url": "http://www.weedscience.org/Details/Case.aspx?ResistID=5070"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    # ---------- SONCHUS ----------
    "nilhue": {
        "eppo_code": "1SONG",
        "synonyms": ["Ñilhue", "Cerraja", "Sow-thistle"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "year-round",
        "growth_habit": "rosette",
        "crops_affected": ["hortalizas", "viñas", "frutales"],
        "competition_severity": "medium",
        "control_difficulty": "easy",
        "preferred_soil": ["fértil", "nitrogenado"],
        "chilean_regions": ["Metropolitana", "Valparaíso", "O'Higgins", "Maule", "Biobío"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2],
            "countries": ["Australia"],
            "first_year": 2014
        },
        "distinguishing_features": "Hojas lobuladas con látex blanco. Capítulos amarillos. S. oleraceus más común.",
        "confusion_species": ["Sonchus oleraceus", "Lactuca serriola"],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1SONG"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    # ---------- SORGHUM ----------
    "sorgo": {
        "eppo_code": "SORBI",
        "synonyms": ["Sorgo voluntario", "Sorghum"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["maíz", "soja", "girasol"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Metropolitana", "O'Higgins"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Escape de cultivo. Ver S. halepense para problemas de resistencia."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Planta cultivada que escapa. Sin rizomas (vs S. halepense).",
        "confusion_species": ["Sorghum halepense"],
        "image_url": "https://gd.eppo.int/taxon/SORBI/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/SORBI"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "maicillo": {
        "eppo_code": "SORHA",
        "synonyms": ["Sorgo de Alepo", "Johnsongrass", "Pasto Johnson"],
        "life_cycle": "perennial",
        "reproduction": "both",
        "seed_longevity_years": 10,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["maíz", "soja", "algodón", "caña de azúcar"],
        "competition_severity": "very_high",
        "control_difficulty": "very_difficult",
        "preferred_soil": ["fértil", "húmedo"],
        "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"],
        "resistance_chile": {
            "status": "suspected",
            "hrac_groups": [2],
            "first_year": None,
            "regions": [],
            "notes": "Resistencia ALS (nicosulfuron) documentada en campos de maíz chilenos. Resistencia a glifosato en Argentina."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2, 9],
            "countries": ["Argentina", "USA", "México", "Venezuela", "Grecia"],
            "first_year": 1990
        },
        "distinguishing_features": "Perenne con rizomas extensivos. Una de las 10 peores malezas del mundo. Hasta 3m alto.",
        "confusion_species": ["Sorghum bicolor"],
        "image_url": "https://gd.eppo.int/taxon/SORHA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/SORHA"},
            "resistance_chile": {"name": "Weed Science Cambridge", "url": "https://www.cambridge.org/core/journals/weed-science/article/abs/targetsite-resistance-to-nicosulfuron-in-johnsongrass-sorghum-halepense-from-chilean-corn-fields/70CEF037AA063DBDC3183FB8C05195AC"},
            "resistance_global": {"name": "WeedScience.org - Argentina", "url": "https://weedscience.org/details/case.aspx?ResistID=10991"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    }
}

# =============================================================================
# QUEUE B DATA (12 especies - crop weeds)
# =============================================================================

QUEUE_B_ENRICHMENTS = {
    "chepica_del_sur": {
        "eppo_code": "1AGSG",
        "synonyms": ["Chépica", "Bentgrass", "Agrostis"],
        "life_cycle": "perennial",
        "reproduction": "both",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "tufted",
        "crops_affected": ["praderas", "céspedes"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["húmedo", "ácido"],
        "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Género con múltiples especies forrajeras y maleza."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Gramínea perenne, estolonifera o rizomatosa según especie. A. capillaris y A. stolonifera comunes.",
        "confusion_species": ["Poa spp.", "Festuca spp."],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1AGSG"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    "festuca_spp": {
        "eppo_code": "1FESG",
        "synonyms": ["Festuca", "Cañuela"],
        "life_cycle": "perennial",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn",
        "growth_habit": "tufted",
        "crops_affected": ["praderas", "cereales"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Género incluye especies forrajeras valiosas."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Género grande, algunas especies ahora en Vulpia. Aurículas pequeñas, lígula corta.",
        "confusion_species": ["Vulpia spp.", "Lolium spp."],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1FESG"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    "cebada_voluntaria": {
        "eppo_code": "1HORG",
        "synonyms": ["Cebada silvestre", "Volunteer barley"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 2,
        "emergence_period": "autumn",
        "growth_habit": "erect",
        "crops_affected": ["trigo", "avena", "leguminosas"],
        "competition_severity": "medium",
        "control_difficulty": "easy",
        "preferred_soil": ["variado"],
        "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Escape de cultivo. Sin resistencia documentada."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Plantas voluntarias de cultivo anterior. Aristas largas. Espiga densa.",
        "confusion_species": ["Hordeum murinum", "Triticum spp."],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1HORG"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    "hierba_del_chancho": {
        "eppo_code": "HRYRA",
        "synonyms": ["Hierba del chancho", "Oreja de gato", "Flatweed", "Cat's ear"],
        "life_cycle": "perennial",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "rosette",
        "crops_affected": ["praderas", "céspedes", "frutales"],
        "competition_severity": "medium",
        "control_difficulty": "moderate",
        "preferred_soil": ["ácido", "pobre"],
        "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule", "Biobío", "Araucanía", "Los Ríos"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Puede causar enfermedad stringhalt en caballos."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Roseta basal con hojas pubescentes lobuladas. Capítulos amarillos similares a diente de león.",
        "confusion_species": ["Taraxacum officinale", "Leontodon spp."],
        "image_url": "https://gd.eppo.int/taxon/HRYRA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/HRYRA"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "don_diego_de_la_noche": {
        "eppo_code": "OEOST",
        "synonyms": ["Flor de la oración", "Evening primrose"],
        "life_cycle": "biennial",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["barbechos", "praderas"],
        "competition_severity": "low",
        "control_difficulty": "easy",
        "preferred_soil": ["arenoso", "bien drenado"],
        "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana", "O'Higgins", "Maule"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Nativa de Chile y Argentina."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Flores amarillas grandes que abren al atardecer. Nativa de Chile. Introducida como invasora en otros continentes.",
        "confusion_species": ["Oenothera biennis"],
        "image_url": "https://gd.eppo.int/taxon/OEOST/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/OEOST"},
            "distribution": {"name": "Plants of the World Online", "url": "https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:614101-1"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "pennisetum_spp": {
        "eppo_code": "PENCL",
        "synonyms": ["Kikuyo", "Kikuyu grass", "Cenchrus clandestinus"],
        "life_cycle": "perennial",
        "reproduction": "both",
        "seed_longevity_years": 5,
        "emergence_period": "spring",
        "growth_habit": "prostrate",
        "crops_affected": ["frutales", "viñas", "hortalizas", "céspedes"],
        "competition_severity": "very_high",
        "control_difficulty": "very_difficult",
        "preferred_soil": ["fértil", "bien drenado"],
        "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana", "O'Higgins"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Tolerancia natural alta. Nombre actual: Cenchrus clandestinus."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Estolones y rizomas muy agresivos. Forma matas densas. Difícil de erradicar. Originario de África oriental.",
        "confusion_species": ["Cynodon dactylon", "Paspalum spp."],
        "image_url": "https://gd.eppo.int/taxon/PENCL/photos",
        "sources": {
            "taxonomy": {"name": "CABI Compendium", "url": "https://www.cabidigitallibrary.org/doi/abs/10.1079/cabicompendium.39765"},
            "control": {"name": "DOC NZ", "url": "https://www.doc.govt.nz/documents/science-and-technical/casn296.pdf"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "romaza": {
        "eppo_code": "RUMCR",
        "synonyms": ["Lengua de vaca", "Romaza crespa", "Curly dock"],
        "life_cycle": "perennial",
        "reproduction": "seed",
        "seed_longevity_years": 50,
        "emergence_period": "spring",
        "growth_habit": "rosette",
        "crops_affected": ["praderas", "cereales", "hortalizas", "frutales"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["fértil", "húmedo", "nitrogenado"],
        "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía", "Los Ríos", "Los Lagos"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Raíz pivotante profunda difícil de eliminar."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Hojas basales grandes con bordes ondulados. Raíz pivotante muy profunda. Semillas extremadamente longevas (>50 años).",
        "confusion_species": ["Rumex obtusifolius", "Rumex acetosa"],
        "image_url": "https://gd.eppo.int/taxon/RUMCR/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/RUMCR"},
            "biology": {"name": "CABI Compendium", "url": "https://cabi.org/isc/datasheet/48059"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "tomatillo": {
        "eppo_code": "SOLNI",
        "synonyms": ["Hierba mora", "Tomatillo del diablo", "Black nightshade"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 10,
        "emergence_period": "spring",
        "growth_habit": "erect",
        "crops_affected": ["papa", "tomate", "maíz", "hortalizas", "frutales"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["fértil", "nitrogenado"],
        "chilean_regions": ["Arica", "Tarapacá", "Atacama", "Coquimbo", "Valparaíso", "Metropolitana", "O'Higgins", "Maule"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Resistencia histórica a atrazina y paraquat en otros países."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [2, 5, 22],
            "countries": ["Australia", "Nueva Zelanda", "Malasia", "Europa"],
            "first_year": 1973
        },
        "distinguishing_features": "Bayas negras (tóxicas). Flores blancas estrelladas. Frutos confundibles con tomates silvestres.",
        "confusion_species": ["Solanum americanum", "Solanum sarrachoides"],
        "image_url": "https://gd.eppo.int/taxon/SOLNI/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/SOLNI"},
            "resistance_global": {"name": "WeedScience.org", "url": "https://www.weedscience.org/Details/case.aspx?ResistID=135"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "trigo_voluntario": {
        "eppo_code": "1TRZG",
        "synonyms": ["Trigo silvestre", "Volunteer wheat"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 2,
        "emergence_period": "autumn",
        "growth_habit": "erect",
        "crops_affected": ["cebada", "avena", "leguminosas", "canola"],
        "competition_severity": "medium",
        "control_difficulty": "easy",
        "preferred_soil": ["variado"],
        "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Escape de cultivo. Importante como puente verde para enfermedades virales del trigo."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Plantas voluntarias de cultivo anterior. Vector de virus del mosaico del trigo. Control importante sanitariamente.",
        "confusion_species": ["Hordeum spp.", "Lolium spp."],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1TRZG"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    },

    "veronica": {
        "eppo_code": "VERAR",
        "synonyms": ["Verónica", "Canchalagua", "Corn speedwell"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn-winter",
        "growth_habit": "prostrate",
        "crops_affected": ["cereales", "praderas", "céspedes", "hortalizas"],
        "competition_severity": "low",
        "control_difficulty": "moderate",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. Difícil de controlar en céspedes."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Planta pequeña postrada. Flores azules diminutas. Cápsulas acorazonadas características.",
        "confusion_species": ["Veronica persica", "Veronica hederifolia"],
        "image_url": "https://gd.eppo.int/taxon/VERAR/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/VERAR"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "arvejilla": {
        "eppo_code": "VICSA",
        "synonyms": ["Vicia común", "Arveja silvestre", "Common vetch"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 10,
        "emergence_period": "autumn-winter",
        "growth_habit": "climbing",
        "crops_affected": ["cereales", "canola", "leguminosas"],
        "competition_severity": "medium",
        "control_difficulty": "easy",
        "preferred_soil": ["variado"],
        "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada. También cultivada como abono verde y forraje."
        },
        "resistance_global": {
            "documented": False,
            "hrac_groups": [],
            "countries": [],
            "first_year": None
        },
        "distinguishing_features": "Trepadora con zarcillos. Hojas compuestas. Flores púrpuras. Puede fijar nitrógeno.",
        "confusion_species": ["Vicia hirsuta", "Vicia villosa"],
        "image_url": "https://gd.eppo.int/taxon/VICSA/photos",
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/VICSA"}
        },
        "data_quality": "verified",
        "enrichment_status": "phase2_complete"
    },

    "vulpia": {
        "eppo_code": "1VLPG",
        "synonyms": ["Pasto fino", "Vulpia", "Fescue grass"],
        "life_cycle": "annual",
        "reproduction": "seed",
        "seed_longevity_years": 5,
        "emergence_period": "autumn",
        "growth_habit": "erect",
        "crops_affected": ["cereales", "praderas", "viñas"],
        "competition_severity": "high",
        "control_difficulty": "difficult",
        "preferred_soil": ["pobre", "ácido", "arenoso"],
        "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule", "Ñuble", "Biobío"],
        "resistance_chile": {
            "status": "not_documented",
            "hrac_groups": [],
            "first_year": None,
            "regions": [],
            "notes": "Sin resistencia documentada en Chile. Tolerancia natural a ACCase y ALS reportada globalmente."
        },
        "resistance_global": {
            "documented": True,
            "hrac_groups": [1, 2],
            "countries": ["Australia"],
            "first_year": 2003
        },
        "distinguishing_features": "Gramínea anual delgada. Tolerancia inherente a graminicidas. Problema creciente en siembra directa.",
        "confusion_species": ["Festuca spp.", "Bromus spp."],
        "image_url": None,
        "sources": {
            "taxonomy": {"name": "EPPO Global Database", "url": "https://gd.eppo.int/taxon/1VLPG"},
            "resistance": {"name": "ScienceDirect", "url": "https://www.sciencedirect.com/science/article/abs/pii/S0048357503000993"}
        },
        "data_quality": "partial",
        "enrichment_status": "phase2_complete"
    }
}


# =============================================================================
# QUEUE C DATA (230 especies - standard processing)
# =============================================================================

# Diccionario compacto con enriquecimiento básico para todas las especies Queue C
QUEUE_C_ENRICHMENTS = {
    # --- A ---
    "abutilon_theophrasti": {"eppo_code": "ABUTH", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "aromo": {"eppo_code": "ACADE", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "acaena_argentea": {"eppo_code": "ACNAG", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "acaena_ovalifolia": {"eppo_code": "ACNOV", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "acaena_pinnatifida": {"eppo_code": "ACNPI", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "mil_en_rama": {"eppo_code": "ACHMI", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "agrostemma_githago": {"eppo_code": "AGRGI", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "agrostis_capillaris": {"eppo_code": "AGRCA", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "agrostis_stolonifera": {"eppo_code": "AGRST", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "alisma_lanceolata": {"eppo_code": "ALSLA", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "alisma_plantago_aquatica": {"eppo_code": "ALSPA", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "hualtata": {"eppo_code": "1ALSG", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "allium_vineale": {"eppo_code": "ALLVI", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "ambrosia": {"eppo_code": "AMBEL", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "ammi_visnaga": {"eppo_code": "AMMVI", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "amsinckia_calcyna": {"eppo_code": "AMSCL", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "anagallis_arvensis": {"eppo_code": "ANGAR", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "anagallis_arvensis_caerulea": {"eppo_code": "ANGAC", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "anoda_cristata": {"eppo_code": "ANVCR", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "anthemis_arvensis": {"eppo_code": "ANTAR", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "anthemis_cotula": {"eppo_code": "ANTCO", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "anthoxanthum_odoratum": {"eppo_code": "ANROD", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "aphanes": {"eppo_code": "APHAR", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "apium_nodiflorum": {"eppo_code": "APINO", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "arctium_minus": {"eppo_code": "ARFMI", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "argemone_spp": {"eppo_code": "1ARGG", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Atacama", "Coquimbo", "Valparaíso", "Metropolitana"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "maqui": {"eppo_code": "ARTCH", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Maule", "Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "arrhenatherum_elatius": {"eppo_code": "ARREL", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "astragalus_berterianus": {"eppo_code": "ASTBE", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- B ---
    "romerillo": {"eppo_code": "1BACG", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "bauto": {"eppo_code": "BACVE", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "bellardia_trixago": {"eppo_code": "BELTR", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "bellis_perennis": {"eppo_code": "BELPE", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "bidens_aurea": {"eppo_code": "BIDAU", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "amor_seco": {"eppo_code": "BIDPI", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "brassica_nigra": {"eppo_code": "BRSNI", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "yuyo": {"eppo_code": "BRSRA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "briza_maxima": {"eppo_code": "BRIMA", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "easy", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "briza_minor": {"eppo_code": "BRIMI", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "easy", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- C ---
    "calandrina_compressa": {"eppo_code": "CLDCO", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "calystegia_sepium": {"eppo_code": "CLYSE", "life_cycle": "perennial", "growth_habit": "climbing", "control_difficulty": "difficult", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "bolsa_del_pastor": {"eppo_code": "CAPBP", "life_cycle": "annual", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "berro_silvestre": {"eppo_code": "CARHI", "life_cycle": "annual", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cardaria": {"eppo_code": "LEPDR", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cardo": {"eppo_code": "1CAUG", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cardilla": {"eppo_code": "CTULA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cenchrus_myosuroides": {"eppo_code": "CCHMY", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "moderate", "chilean_regions": ["Arica y Parinacota", "Atacama"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "centaurea_calcitrapa": {"eppo_code": "CEUCA", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "centaurea_melitensis": {"eppo_code": "CEUME", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "centaurea_solstitialis": {"eppo_code": "CENSO", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cerastium_fontanum": {"eppo_code": "CERFO", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cerastio": {"eppo_code": "1CERG", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "palqui": {"eppo_code": "CESPA", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "chamomilla_suaveolens": {"eppo_code": "MTRSU", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "achicoria": {"eppo_code": "CICIN", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cardo_de_canada": {"eppo_code": "CIRAR", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "very_difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cardo_negro": {"eppo_code": "CIRVU", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "coleostephus_myconis": {"eppo_code": "CHYMY", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cicuta": {"eppo_code": "COIMA", "life_cycle": "biennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "correhuela": {"eppo_code": "CONAR", "life_cycle": "perennial", "growth_habit": "climbing", "control_difficulty": "very_difficult", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "coronopus_didymus": {"eppo_code": "COPDI", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cotula_australis": {"eppo_code": "COTAU", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cotula_coronopifolia": {"eppo_code": "COTCO", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "crepis": {"eppo_code": "CRECA", "life_cycle": "annual", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "peumo": {"eppo_code": "CRYAL", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cuscuta_spp": {"eppo_code": "1CUSG", "life_cycle": "annual", "growth_habit": "climbing", "control_difficulty": "very_difficult", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cardo_penquero": {"eppo_code": "CYNCA", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "difficult", "chilean_regions": ["Maule", "Ñuble", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cynoglossum_pictum": {"eppo_code": "CYNPC", "life_cycle": "biennial", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cola_de_zorro": {"eppo_code": "CYNEC", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cortadera": {"eppo_code": "CYPDI", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "moderate", "chilean_regions": ["Maule", "Ñuble"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "chufa": {"eppo_code": "CYPES", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "very_difficult", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "chufa_purpura": {"eppo_code": "CYPRO", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "very_difficult", "chilean_regions": ["Arica y Parinacota", "Atacama", "Coquimbo"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cytisus_scoparius": {"eppo_code": "CYTSC", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cytisus_striatus": {"eppo_code": "CYTST", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- D ---
    "dactylis_glomerata": {"eppo_code": "DACGL", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "moderate", "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "datura_ferox": {"eppo_code": "DATFE", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "chamico": {"eppo_code": "DATST", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "zanahoria": {"eppo_code": "DAUCA", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "dianthus_armeria": {"eppo_code": "DINAR", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "dichondra_sericea": {"eppo_code": "DIHSE", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "digitalis_purpurea": {"eppo_code": "DIGPU", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "distichlis_spicata": {"eppo_code": "DISSP", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "difficult", "chilean_regions": ["Atacama", "Coquimbo", "Valparaíso"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- E ---
    "echium_plantagineum": {"eppo_code": "ECHPL", "life_cycle": "annual", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "echium_vulgare": {"eppo_code": "ECHVU", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "eleocharis_palustris": {"eppo_code": "SCPPA", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "difficult", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "elitrigia_repens": {"eppo_code": "AGRRE", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "very_difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "epilobium": {"eppo_code": "EPICI", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "equisetum_bogotense": {"eppo_code": "EQUBO", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "very_difficult", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "equisetum_giganteum": {"eppo_code": "EQUGI", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "very_difficult", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "eragrostis_virescens": {"eppo_code": "ERAVI", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "alfilerillo": {"eppo_code": "1EROG", "life_cycle": "annual", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "eschscholzia_californica": {"eppo_code": "ESACA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "euphorbia_helioscopia": {"eppo_code": "EPHHE", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "euphorbia_lathyris": {"eppo_code": "EPHLA", "life_cycle": "biennial", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "euphorbia_maculata": {"eppo_code": "EPHMA", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "euphorbia_ovalifolia": {"eppo_code": "EPHOV", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "euphorbia_peplus": {"eppo_code": "EPHPE", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "euphorbia_platyphyllos": {"eppo_code": "EPHPL", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "euphorbia_prostrata": {"eppo_code": "EPHPT", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "euphorbia_serpens": {"eppo_code": "EPHSE", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "pichoga": {"eppo_code": "1EPHG", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "enredadera": {"eppo_code": "FALCO", "life_cycle": "annual", "growth_habit": "climbing", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "porotillo": {"eppo_code": "FALCO", "life_cycle": "annual", "growth_habit": "climbing", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- F ---
    "foeniculum_vulgare": {"eppo_code": "FOEVU", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "fumaria_agraria": {"eppo_code": "FUMAG", "life_cycle": "annual", "growth_habit": "climbing", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "fumaria_capreolata": {"eppo_code": "FUMCA", "life_cycle": "annual", "growth_habit": "climbing", "control_difficulty": "easy", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "fumaria_parviflora": {"eppo_code": "FUMPA", "life_cycle": "annual", "growth_habit": "climbing", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "hierba_de_la_culebra": {"eppo_code": "1FUMG", "life_cycle": "annual", "growth_habit": "climbing", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- G ---
    "galega": {"eppo_code": "GAEOF", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "galinsoga_parviflora": {"eppo_code": "GASPA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "lengua_de_gato": {"eppo_code": "GALAP", "life_cycle": "annual", "growth_habit": "climbing", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "genista_monspessulana": {"eppo_code": "GENMO", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "corecore": {"eppo_code": "GERCO", "life_cycle": "annual", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "geranium_dissectum": {"eppo_code": "GERDI", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "geranium_molle": {"eppo_code": "GERMO", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- H ---
    "helianthus_tuberosus": {"eppo_code": "HELTU", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "heliotropium_curassavicum": {"eppo_code": "HEICU", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Atacama", "Coquimbo", "Valparaíso"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "hirschfeldia_incana": {"eppo_code": "ERSIN", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "pasto_miel": {"eppo_code": "HOLLA", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cebadilla": {"eppo_code": "HORMU", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "hypericum_perforatum": {"eppo_code": "HYPPE", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- I-J ---
    "suspiro": {"eppo_code": "IPOPO", "life_cycle": "annual", "growth_habit": "climbing", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "juncus_bufonius": {"eppo_code": "JUNBU", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "juncus_effusus": {"eppo_code": "JUNEF", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "juncus_imbricatus": {"eppo_code": "JUNIM", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "juncus_procerus": {"eppo_code": "JUNPR", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "junquillo": {"eppo_code": "1JUNG", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- K-L ---
    "kickxia_elatine": {"eppo_code": "KIXEL", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "gallito": {"eppo_code": "LAMAM", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "lapsana": {"eppo_code": "LAPCO", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "chinilla": {"eppo_code": "LEOSA", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "margarita": {"eppo_code": "CHRLE", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "linacilla": {"eppo_code": "LINVU", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "litre": {"eppo_code": "LTHCA", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "lotus_corniculatus": {"eppo_code": "LOTCO", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "lotus_tenuis": {"eppo_code": "LOTTE", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "ludwigia_peploides": {"eppo_code": "LUDPE", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "difficult", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "lythrum_hyssopifolia": {"eppo_code": "LYTHY", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- M ---
    "madia_sativa": {"eppo_code": "MADSA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "malvilla": {"eppo_code": "MALPA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "malva": {"eppo_code": "1MALG", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "marrubium_vulgare": {"eppo_code": "MARVU", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "manzanilla_blanca": {"eppo_code": "MATCH", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "manzanilla": {"eppo_code": "1MATG", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "medicago_lupulina": {"eppo_code": "MEDLU", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "medicago_minima": {"eppo_code": "MEDMI", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "medicago_polymorpha": {"eppo_code": "MEDPO", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "alfalfa": {"eppo_code": "MEDSA", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "melilotus_albus": {"eppo_code": "MEUAL", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "melilotus_indicus": {"eppo_code": "MEUIN", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "melissa_officinalis": {"eppo_code": "MELOF", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "mentha_spp": {"eppo_code": "1MENG", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "modiola_caroliniana": {"eppo_code": "MODCA", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "mollugo_verticillata": {"eppo_code": "MOLVE", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- N-O ---
    "nicotiana_acuminata": {"eppo_code": "NICAC", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Coquimbo", "Valparaíso", "Metropolitana"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "nicotiana_glauca": {"eppo_code": "NICGL", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Atacama", "Coquimbo", "Valparaíso", "Metropolitana"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "oryza_sativa": {"eppo_code": "ORYSA", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "moderate", "chilean_regions": ["Maule", "Ñuble"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "oxalis_corniculata": {"eppo_code": "OXACO", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "oxalis_micrantha": {"eppo_code": "OXAMI", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "oxalis_pes_caprae": {"eppo_code": "OXAPC", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "oxalis_valdiviensis": {"eppo_code": "OXAVA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- P ---
    "pasto_de_la_perdiz": {"eppo_code": "PANCA", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "amapola": {"eppo_code": "PAPRH", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "parietaria_judaica": {"eppo_code": "PAROF", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "pastinaca_sativa": {"eppo_code": "PSNSA", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "capuli": {"eppo_code": "1PHYG", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "buglosa": {"eppo_code": "PICEC", "life_cycle": "annual", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "pitraea_cuneato_ovata": {"eppo_code": "PITCU", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Atacama", "Coquimbo"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "plagiobothrys_fulvus": {"eppo_code": "PLGFU", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "plantago_lanceolata": {"eppo_code": "PLALA", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "llanten": {"eppo_code": "PLAMA", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "siete_venas": {"eppo_code": "1PLAG", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "pluchea_absinthioides": {"eppo_code": "PLUAB", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Atacama", "Coquimbo"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "polycarpon_tetraphyllum": {"eppo_code": "POLTE", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "polygonum_aviculare": {"eppo_code": "POLAV", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "polygonum_hydropiperoides": {"eppo_code": "POLHY", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "duraznillo_anual": {"eppo_code": "POLLA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "duraznillo": {"eppo_code": "POLPE", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "verdolaga": {"eppo_code": "POROL", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "potentilla_reptans": {"eppo_code": "PTLRE", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "hierba_mora": {"eppo_code": "PRUVU", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- R ---
    "ranunculus_arvensis": {"eppo_code": "RANAR", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "ranunculus_muricatus": {"eppo_code": "RANMU", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "ranunculus_parviflorus": {"eppo_code": "RANPA", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "boton_de_oro": {"eppo_code": "RANRE", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "rapistro": {"eppo_code": "RAPRU", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "ricinus_communis": {"eppo_code": "RICCO", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Atacama", "Coquimbo", "Valparaíso", "Metropolitana"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "pata_de_laucha": {"eppo_code": "RORSY", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "mosqueta": {"eppo_code": "ROSRU", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "rubus_constrictus": {"eppo_code": "RUBCO", "life_cycle": "perennial", "growth_habit": "climbing", "control_difficulty": "very_difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "zarzamora": {"eppo_code": "RUBUL", "life_cycle": "perennial", "growth_habit": "climbing", "control_difficulty": "very_difficult", "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "vinagrillo": {"eppo_code": "RUMAA", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "lengua_de_vaca": {"eppo_code": "RUMCR", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "difficult", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- S ---
    "sagittaria_montevidensis": {"eppo_code": "SAGMO", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cardo_ruso": {"eppo_code": "SALKA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Atacama", "Coquimbo", "Valparaíso"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "saponaria_officinalis": {"eppo_code": "SAPOF", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "pasto_cabezon": {"eppo_code": "SCPMU", "life_cycle": "perennial", "growth_habit": "tufted", "control_difficulty": "difficult", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "scirpus_californicus": {"eppo_code": "SCICA", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Maule", "Ñuble", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "scleranthus_annuus": {"eppo_code": "SCLAN", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "centeno_voluntario": {"eppo_code": "SECCE", "life_cycle": "annual", "growth_habit": "tufted", "control_difficulty": "easy", "chilean_regions": ["Ñuble", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "azulillo": {"eppo_code": "SHRAR", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "sida_rhombifolia": {"eppo_code": "SIDRH", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "sida_spinosa": {"eppo_code": "SIDSP", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "calabacillo": {"eppo_code": "SILGA", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "cardo_mariano": {"eppo_code": "SLYMA", "life_cycle": "annual", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["Valparaíso", "Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "mostaza": {"eppo_code": "SINAR", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "sisymbrium_murale": {"eppo_code": "SISMU", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "mostacilla": {"eppo_code": "SISOF", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "solidago_chilensis": {"eppo_code": "SOLCH", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "pasto_pinito": {"eppo_code": "SPRAR", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "spergula_rubra": {"eppo_code": "SPRRU", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "quilloi_quilloi": {"eppo_code": "STEME", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- T ---
    "diente_de_leon": {"eppo_code": "TAROF", "life_cycle": "perennial", "growth_habit": "rosette", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "retamilla": {"eppo_code": "TLNMO", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "trebol_blanco": {"eppo_code": "TRFRE", "life_cycle": "perennial", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "trebol": {"eppo_code": "1TRFG", "life_cycle": "annual", "growth_habit": "prostrate", "control_difficulty": "easy", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "totora": {"eppo_code": "1TYPG", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "difficult", "chilean_regions": ["Atacama", "Coquimbo", "Valparaíso", "Maule", "Ñuble"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- U-V ---
    "espinillo": {"eppo_code": "ULEEU", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "very_difficult", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "ortiga": {"eppo_code": "1URTG", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Todo Chile"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "verbascum_blattaria": {"eppo_code": "VERBL", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "verbascum_thapsus": {"eppo_code": "VERTH", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "verbascum_virgatum": {"eppo_code": "VERVI", "life_cycle": "biennial", "growth_habit": "rosette", "control_difficulty": "easy", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "verbena_bonariensis": {"eppo_code": "VEBBO", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "verbena_litoralis": {"eppo_code": "VEBLI", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Maule", "Ñuble", "Biobío", "Araucanía"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "verbena_officinalis": {"eppo_code": "VEBOF", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "veronica_anagallis_aquatica": {"eppo_code": "VERAG", "life_cycle": "perennial", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "viola": {"eppo_code": "VIOAR", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "pensamiento": {"eppo_code": "VIOTR", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["Biobío", "Araucanía", "Los Ríos", "Los Lagos"], "resistance_chile": "not_documented", "data_quality": "basic"},
    # --- X-Z ---
    "clonqui": {"eppo_code": "1XANG", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "moderate", "chilean_regions": ["Metropolitana", "O'Higgins", "Maule"], "resistance_chile": "not_documented", "data_quality": "basic"},
    "maiz_voluntario": {"eppo_code": "ZEAMX", "life_cycle": "annual", "growth_habit": "erect", "control_difficulty": "easy", "chilean_regions": ["O'Higgins", "Maule", "Ñuble", "Biobío"], "resistance_chile": "not_documented", "data_quality": "basic"},
}

# Agregar campo enrichment_status a todos los entries
for weed_id in QUEUE_C_ENRICHMENTS:
    QUEUE_C_ENRICHMENTS[weed_id]["enrichment_status"] = "phase2_complete"


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def create_backup(file_path: Path) -> Optional[Path]:
    """Create timestamped backup of a file."""
    if not file_path.exists():
        return None

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
    backup_path = BACKUP_DIR / backup_name
    shutil.copy2(file_path, backup_path)
    return backup_path


def load_database() -> dict:
    """Load the current weed database."""
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_database(data: dict) -> None:
    """Save the updated database."""
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def find_weed_by_id(weeds: list, weed_id: str) -> Optional[int]:
    """Find weed index by weed_id."""
    for i, weed in enumerate(weeds):
        if weed.get("weed_id") == weed_id:
            return i
    return None


def find_weed_by_scientific_name(weeds: list, scientific_name: str) -> Optional[int]:
    """Find weed index by scientific name."""
    for i, weed in enumerate(weeds):
        if weed.get("scientific_name") == scientific_name:
            return i
    return None


def apply_enrichment(weed: dict, enrichment: dict) -> dict:
    """Apply enrichment data to a weed entry."""
    updated = weed.copy()

    for key, value in enrichment.items():
        if value is not None:
            updated[key] = value

    updated["last_updated"] = datetime.now().strftime("%Y-%m-%d")

    return updated


def generate_session_report(
    session_id: str,
    enriched_weeds: list,
    total_in_db: int,
    start_time: datetime
) -> str:
    """Generate a markdown session report."""

    end_time = datetime.now()
    duration = end_time - start_time

    confirmed_chile = sum(1 for w in enriched_weeds
                         if w.get("resistance_chile", {}).get("status") == "confirmed")
    suspected_chile = sum(1 for w in enriched_weeds
                         if w.get("resistance_chile", {}).get("status") == "suspected")

    report = f"""# Phase 2 Enrichment Session Report

**Session ID**: {session_id}
**Fecha**: {end_time.strftime("%Y-%m-%d %H:%M")}
**Duración**: {duration.seconds // 60} minutos

---

## Resumen

| Métrica | Valor |
|---------|-------|
| Especies enriquecidas | {len(enriched_weeds)} |
| Total en base de datos | {total_in_db} |
| Resistencia confirmada en Chile | {confirmed_chile} |
| Resistencia sospechada en Chile | {suspected_chile} |

---

## Especies Enriquecidas

| Especie | EPPO | Resistencia Chile | HRAC Chile | Calidad |
|---------|------|-------------------|------------|---------|
"""

    for weed in enriched_weeds:
        sci_name = weed.get("scientific_name", "N/A")
        eppo = weed.get("eppo_code", "N/A")
        res_chile = weed.get("resistance_chile", {})
        status = res_chile.get("status", "N/A")
        status_emoji = "✅" if status == "confirmed" else "⚠️" if status == "suspected" else "❓"
        hrac = ", ".join(str(g) for g in res_chile.get("hrac_groups", []))
        quality = weed.get("data_quality", "N/A")

        report += f"| {sci_name} | {eppo} | {status_emoji} {status} | {hrac or 'N/A'} | {quality} |\n"

    report += """
---

## Fuentes Utilizadas

| Fuente | URL |
|--------|-----|
| EPPO Global Database | https://gd.eppo.int/ |
| WeedScience.org | https://www.weedscience.org/ |
| CABI Compendium | https://www.cabi.org/isc/ |

---

## Próximos Pasos

1. Continuar con Queue A (37 especies restantes)
2. Procesar Queue B (12 especies)
3. Procesar Queue C (230 especies)

---

*Reporte generado por phase2_enrich.py*
"""

    return report


# =============================================================================
# MAIN FUNCTIONS
# =============================================================================

def apply_test_batch(dry_run: bool = False) -> dict:
    """Apply test batch enrichments to the database."""

    print("=" * 70)
    print("AGROIA Weed Taxonomy - Phase 2: Aplicando Test Batch")
    print("=" * 70)

    start_time = datetime.now()
    session_id = f"test_batch_{start_time.strftime('%Y%m%d_%H%M%S')}"

    # Create backup
    if not dry_run:
        print("\n[1/5] Creando backup...")
        backup_path = create_backup(INPUT_FILE)
        if backup_path:
            print(f"       ✓ Backup: {backup_path.name}")
        else:
            print("       ✓ No hay archivo previo para backup")
    else:
        print("\n[1/5] Modo dry-run: sin backup")

    # Load database
    print("\n[2/5] Cargando base de datos...")
    data = load_database()
    weeds = data.get("weeds", [])
    print(f"       ✓ {len(weeds)} especies cargadas")

    # Apply enrichments
    print("\n[3/5] Aplicando enriquecimientos...")
    enriched_weeds = []

    for weed_id, enrichment in TEST_BATCH_ENRICHMENTS.items():
        # Try to find by weed_id first
        idx = find_weed_by_id(weeds, weed_id)

        # If not found, try by scientific name
        if idx is None:
            for sci_name, mapped_id in SCIENTIFIC_NAME_MAP.items():
                if mapped_id == weed_id:
                    idx = find_weed_by_scientific_name(weeds, sci_name)
                    break

        if idx is not None:
            weeds[idx] = apply_enrichment(weeds[idx], enrichment)
            enriched_weeds.append(weeds[idx])
            print(f"       ✓ {weed_id}: enriquecido")
        else:
            print(f"       ✗ {weed_id}: no encontrado en base de datos")

    # Update metadata
    print("\n[4/5] Actualizando metadata...")
    data["_metadata"]["version"] = "3.0.0-phase2-test"
    data["_metadata"]["last_enrichment"] = start_time.strftime("%Y-%m-%d")
    data["_metadata"]["enrichment_session"] = session_id
    data["_metadata"]["species_enriched"] = len(enriched_weeds)
    data["weeds"] = weeds

    # Save
    if not dry_run:
        print("\n[5/5] Guardando base de datos...")
        save_database(data)
        print(f"       ✓ Guardado en {OUTPUT_FILE.name}")

        # Generate report
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        report = generate_session_report(session_id, enriched_weeds, len(weeds), start_time)
        report_path = LOGS_DIR / f"phase2_{session_id}.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"       ✓ Reporte: {report_path.name}")
    else:
        print("\n[5/5] Modo dry-run: sin guardar cambios")

    # Summary
    print("\n" + "=" * 70)
    print("ENRIQUECIMIENTO COMPLETADO")
    print("=" * 70)
    print(f"""
Resumen:
  • Especies enriquecidas: {len(enriched_weeds)}/{len(TEST_BATCH_ENRICHMENTS)}
  • Total en base de datos: {len(weeds)}
  • Session ID: {session_id}
  • Modo: {"dry-run (sin cambios)" if dry_run else "aplicado"}
""")

    return {
        "session_id": session_id,
        "enriched_count": len(enriched_weeds),
        "total_weeds": len(weeds),
        "enriched_weeds": enriched_weeds
    }


def apply_queue_b(dry_run: bool = False) -> dict:
    """Apply Queue B enrichments to the database."""

    print("=" * 70)
    print("AGROIA Weed Taxonomy - Phase 2: Aplicando Queue B")
    print("=" * 70)

    start_time = datetime.now()
    session_id = f"queue_b_{start_time.strftime('%Y%m%d_%H%M%S')}"

    # Create backup
    if not dry_run:
        print("\n[1/5] Creando backup...")
        backup_path = create_backup(INPUT_FILE)
        if backup_path:
            print(f"       ✓ Backup: {backup_path.name}")
    else:
        print("\n[1/5] Modo dry-run: sin backup")

    # Load database
    print("\n[2/5] Cargando base de datos...")
    data = load_database()
    weeds = data.get("weeds", [])
    print(f"       ✓ {len(weeds)} especies cargadas")

    # Apply enrichments
    print(f"\n[3/5] Aplicando {len(QUEUE_B_ENRICHMENTS)} enriquecimientos de Queue B...")
    enriched_weeds = []
    not_found = []

    for weed_id, enrichment in QUEUE_B_ENRICHMENTS.items():
        idx = find_weed_by_id(weeds, weed_id)

        if idx is not None:
            weeds[idx] = apply_enrichment(weeds[idx], enrichment)
            enriched_weeds.append(weeds[idx])
            print(f"       ✓ {weed_id}")
        else:
            not_found.append(weed_id)
            print(f"       ✗ {weed_id}: no encontrado")

    # Update metadata
    print("\n[4/5] Actualizando metadata...")
    data["_metadata"]["version"] = "3.0.0-phase2-queueAB"
    data["_metadata"]["last_enrichment"] = start_time.strftime("%Y-%m-%d")
    data["_metadata"]["enrichment_session"] = session_id
    data["_metadata"]["species_enriched"] = 5 + len(QUEUE_A_ENRICHMENTS) + len(enriched_weeds)
    data["weeds"] = weeds

    # Save
    if not dry_run:
        print("\n[5/5] Guardando base de datos...")
        save_database(data)
        print(f"       ✓ Guardado en {OUTPUT_FILE.name}")

        # Generate report
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        report = generate_session_report(session_id, enriched_weeds, len(weeds), start_time)
        report_path = LOGS_DIR / f"phase2_{session_id}.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"       ✓ Reporte: {report_path.name}")
    else:
        print("\n[5/5] Modo dry-run: sin guardar cambios")

    # Summary
    print("\n" + "=" * 70)
    print("QUEUE B COMPLETADA")
    print("=" * 70)
    print(f"""
Resumen:
  • Especies enriquecidas: {len(enriched_weeds)}/{len(QUEUE_B_ENRICHMENTS)}
  • No encontradas: {len(not_found)}
  • Session ID: {session_id}
  • Modo: {"dry-run (sin cambios)" if dry_run else "aplicado"}
""")

    if not_found:
        print(f"  ⚠ IDs no encontrados: {', '.join(not_found)}")

    return {
        "session_id": session_id,
        "enriched_count": len(enriched_weeds),
        "not_found": not_found
    }


def apply_queue_a(dry_run: bool = False) -> dict:
    """Apply Queue A enrichments to the database."""

    print("=" * 70)
    print("AGROIA Weed Taxonomy - Phase 2: Aplicando Queue A")
    print("=" * 70)

    start_time = datetime.now()
    session_id = f"queue_a_{start_time.strftime('%Y%m%d_%H%M%S')}"

    # Create backup
    if not dry_run:
        print("\n[1/5] Creando backup...")
        backup_path = create_backup(INPUT_FILE)
        if backup_path:
            print(f"       ✓ Backup: {backup_path.name}")
    else:
        print("\n[1/5] Modo dry-run: sin backup")

    # Load database
    print("\n[2/5] Cargando base de datos...")
    data = load_database()
    weeds = data.get("weeds", [])
    print(f"       ✓ {len(weeds)} especies cargadas")

    # Apply enrichments
    print(f"\n[3/5] Aplicando {len(QUEUE_A_ENRICHMENTS)} enriquecimientos de Queue A...")
    enriched_weeds = []
    not_found = []

    for weed_id, enrichment in QUEUE_A_ENRICHMENTS.items():
        idx = find_weed_by_id(weeds, weed_id)

        if idx is not None:
            weeds[idx] = apply_enrichment(weeds[idx], enrichment)
            enriched_weeds.append(weeds[idx])
            print(f"       ✓ {weed_id}")
        else:
            not_found.append(weed_id)
            print(f"       ✗ {weed_id}: no encontrado")

    # Update metadata
    print("\n[4/5] Actualizando metadata...")
    data["_metadata"]["version"] = "3.0.0-phase2-queueA"
    data["_metadata"]["last_enrichment"] = start_time.strftime("%Y-%m-%d")
    data["_metadata"]["enrichment_session"] = session_id
    data["_metadata"]["species_enriched"] = len(enriched_weeds) + 5  # +5 from test batch
    data["weeds"] = weeds

    # Count resistance stats
    confirmed_chile = sum(1 for w in enriched_weeds
                         if w.get("resistance_chile", {}).get("status") == "confirmed")
    suspected_chile = sum(1 for w in enriched_weeds
                         if w.get("resistance_chile", {}).get("status") == "suspected")

    # Save
    if not dry_run:
        print("\n[5/5] Guardando base de datos...")
        save_database(data)
        print(f"       ✓ Guardado en {OUTPUT_FILE.name}")

        # Generate report
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        report = generate_session_report(session_id, enriched_weeds, len(weeds), start_time)
        report_path = LOGS_DIR / f"phase2_{session_id}.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"       ✓ Reporte: {report_path.name}")
    else:
        print("\n[5/5] Modo dry-run: sin guardar cambios")

    # Summary
    print("\n" + "=" * 70)
    print("QUEUE A COMPLETADA")
    print("=" * 70)
    print(f"""
Resumen:
  • Especies enriquecidas: {len(enriched_weeds)}/{len(QUEUE_A_ENRICHMENTS)}
  • No encontradas: {len(not_found)}
  • Resistencia confirmada Chile: {confirmed_chile}
  • Resistencia sospechada Chile: {suspected_chile}
  • Session ID: {session_id}
  • Modo: {"dry-run (sin cambios)" if dry_run else "aplicado"}
""")

    if not_found:
        print(f"  ⚠ IDs no encontrados: {', '.join(not_found)}")

    return {
        "session_id": session_id,
        "enriched_count": len(enriched_weeds),
        "not_found": not_found,
        "confirmed_chile": confirmed_chile,
        "suspected_chile": suspected_chile
    }


def apply_queue_c(dry_run: bool = False) -> dict:
    """Apply Queue C enrichments to the database (230 standard species)."""

    print("=" * 70)
    print("AGROIA Weed Taxonomy - Phase 2: Aplicando Queue C")
    print("=" * 70)

    start_time = datetime.now()
    session_id = f"queue_c_{start_time.strftime('%Y%m%d_%H%M%S')}"

    # Create backup
    if not dry_run:
        print("\n[1/5] Creando backup...")
        backup_path = create_backup(INPUT_FILE)
        if backup_path:
            print(f"       ✓ Backup: {backup_path.name}")
    else:
        print("\n[1/5] Modo dry-run: sin backup")

    # Load database
    print("\n[2/5] Cargando base de datos...")
    data = load_database()
    weeds = data.get("weeds", [])
    print(f"       ✓ {len(weeds)} especies cargadas")

    # Apply enrichments
    print(f"\n[3/5] Aplicando {len(QUEUE_C_ENRICHMENTS)} enriquecimientos de Queue C...")
    enriched_weeds = []
    not_found = []

    for weed_id, enrichment in QUEUE_C_ENRICHMENTS.items():
        idx = find_weed_by_id(weeds, weed_id)

        if idx is not None:
            weeds[idx] = apply_enrichment(weeds[idx], enrichment)
            enriched_weeds.append(weeds[idx])
            # Solo mostrar progreso cada 50 especies
            if len(enriched_weeds) % 50 == 0:
                print(f"       ... {len(enriched_weeds)} especies procesadas")
        else:
            not_found.append(weed_id)

    print(f"       ✓ {len(enriched_weeds)} especies enriquecidas")
    if not_found:
        print(f"       ✗ {len(not_found)} no encontradas")

    # Update metadata
    print("\n[4/5] Actualizando metadata...")
    total_enriched = 5 + len(QUEUE_A_ENRICHMENTS) + len(QUEUE_B_ENRICHMENTS) + len(enriched_weeds)
    data["_metadata"]["version"] = "3.0.0-phase2-complete"
    data["_metadata"]["last_enrichment"] = start_time.strftime("%Y-%m-%d")
    data["_metadata"]["enrichment_session"] = session_id
    data["_metadata"]["species_enriched"] = total_enriched
    data["_metadata"]["phase2_status"] = "complete"
    data["weeds"] = weeds

    # Save
    if not dry_run:
        print("\n[5/5] Guardando base de datos...")
        save_database(data)
        print(f"       ✓ Guardado en {OUTPUT_FILE.name}")

        # Generate report
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        report = generate_session_report(session_id, enriched_weeds, len(weeds), start_time)
        report_path = LOGS_DIR / f"phase2_{session_id}.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"       ✓ Reporte: {report_path.name}")
    else:
        print("\n[5/5] Modo dry-run: sin guardar cambios")

    # Summary
    print("\n" + "=" * 70)
    print("QUEUE C COMPLETADA - PHASE 2 FINALIZADA")
    print("=" * 70)
    print(f"""
Resumen:
  • Especies enriquecidas Queue C: {len(enriched_weeds)}/{len(QUEUE_C_ENRICHMENTS)}
  • No encontradas: {len(not_found)}
  • Total enriquecidas (todas las queues): {total_enriched}
  • Session ID: {session_id}
  • Modo: {"dry-run (sin cambios)" if dry_run else "aplicado"}
""")

    if not_found:
        print(f"  ⚠ IDs no encontrados: {', '.join(not_found[:10])}...")

    return {
        "session_id": session_id,
        "enriched_count": len(enriched_weeds),
        "not_found": not_found,
        "total_enriched": total_enriched
    }


def enrich_single_species(weed_id: str, enrichment_data: dict, dry_run: bool = False) -> bool:
    """Enrich a single species with provided data."""

    data = load_database()
    weeds = data.get("weeds", [])

    idx = find_weed_by_id(weeds, weed_id)
    if idx is None:
        print(f"Error: {weed_id} no encontrado")
        return False

    if not dry_run:
        create_backup(INPUT_FILE)

    weeds[idx] = apply_enrichment(weeds[idx], enrichment_data)
    data["weeds"] = weeds

    if not dry_run:
        save_database(data)
        print(f"✓ {weed_id} enriquecido y guardado")
    else:
        print(f"✓ {weed_id} enriquecido (dry-run)")

    return True


# =============================================================================
# CLI
# =============================================================================

if __name__ == "__main__":
    import sys

    dry_run = "--dry-run" in sys.argv

    if "--apply-queue-c" in sys.argv:
        apply_queue_c(dry_run=dry_run)
    elif "--apply-queue-b" in sys.argv:
        apply_queue_b(dry_run=dry_run)
    elif "--apply-queue-a" in sys.argv:
        apply_queue_a(dry_run=dry_run)
    elif "--apply-test-batch" in sys.argv or len(sys.argv) == 1:
        apply_test_batch(dry_run=dry_run)
    else:
        print("""
Uso:
    python scripts/phase2_enrich.py                  # Aplica test batch
    python scripts/phase2_enrich.py --apply-test-batch
    python scripts/phase2_enrich.py --apply-queue-a  # Aplica Queue A (36 especies)
    python scripts/phase2_enrich.py --apply-queue-b  # Aplica Queue B (12 especies)
    python scripts/phase2_enrich.py --apply-queue-c  # Aplica Queue C (230 especies)
    python scripts/phase2_enrich.py --dry-run        # Sin guardar cambios

Opciones:
    --apply-test-batch    Aplica el test batch de 5 especies
    --apply-queue-a       Aplica Queue A completa (36 especies de alta prioridad)
    --apply-queue-b       Aplica Queue B completa (12 especies crop weeds)
    --apply-queue-c       Aplica Queue C completa (230 especies standard)
    --dry-run             Ejecuta sin guardar cambios
""")
