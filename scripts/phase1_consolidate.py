#!/usr/bin/env python3
"""
AGROIA Weed Taxonomy - Phase 1: Data Consolidation
Processes chilean_weeds_enriched_v2.json into structured format with work queues.

Usage:
    python scripts/phase1_consolidate.py

Output:
    - data/output/chilean_weeds_phase1.json
    - data/queues/queue_A_high_priority.json
    - data/queues/queue_B_crop_weeds.json
    - data/queues/queue_C_standard.json
    - data/queues/queue_D_verification.json
    - data/output/phase1_report.md
"""

import json
import re
import shutil
from datetime import datetime
from pathlib import Path

# =============================================================================
# CONFIGURATION
# =============================================================================

BASE_DIR = Path(__file__).parent.parent
INPUT_FILE = BASE_DIR / "data/input/chilean_weeds_enriched_v2.json"
OUTPUT_DIR = BASE_DIR / "data/output"
QUEUE_DIR = BASE_DIR / "data/queues"
BACKUP_DIR = BASE_DIR / "data/backups"

# Valid values for schema validation
VALID_WEED_TYPES = {"grass", "sedge", "broadleaf", "aquatic", "fern"}
VALID_CHILEAN_REGIONS = {
    "Arica y Parinacota", "Tarapacá", "Antofagasta", "Atacama", "Coquimbo",
    "Valparaíso", "Metropolitana", "O'Higgins", "Maule", "Ñuble", "Biobío",
    "La Araucanía", "Los Ríos", "Los Lagos", "Aysén", "Magallanes"
}

# Data sources documentation (included in output JSON)
DATA_SOURCES = {
    "taxonomy_scientific": {
        "EPPO": {
            "url": "https://gd.eppo.int/",
            "provides": ["scientific_name", "eppo_code", "family", "synonyms", "distribution"],
            "notes": "Primary source for European/global weed taxonomy. Search by common or scientific name."
        },
        "GRIN_USDA": {
            "url": "https://npgsweb.ars-grin.gov/gringlobal/taxon/taxonomysearch",
            "provides": ["scientific_name", "family", "synonyms", "accepted_name"],
            "notes": "USDA Germplasm database. Good for resolving taxonomic synonyms."
        },
        "ITIS": {
            "url": "https://www.itis.gov/",
            "provides": ["scientific_name", "family", "taxonomic_hierarchy"],
            "notes": "Integrated Taxonomic Information System. Official US taxonomy."
        },
        "ThePlantList": {
            "url": "http://www.theplantlist.org/",
            "provides": ["accepted_scientific_name", "synonyms"],
            "notes": "Resolves which scientific name is currently accepted."
        }
    },
    "weed_biology": {
        "CABI_ISC": {
            "url": "https://www.cabidigitallibrary.org/product/qi",
            "provides": ["life_cycle", "reproduction", "habitat", "distribution", "control_methods"],
            "notes": "Invasive Species Compendium. Detailed datasheets for major weeds."
        },
        "WeedScience_org": {
            "url": "https://www.weedscience.org/",
            "provides": ["resistance_cases", "hrac_groups_affected", "countries_with_resistance"],
            "notes": "International Herbicide-Resistant Weed Database. Critical for resistance info."
        }
    },
    "chilean_context": {
        "SAG_Chile": {
            "url": "https://www.sag.gob.cl/",
            "provides": ["quarantine_status", "regulated_pests", "chilean_distribution"],
            "notes": "Chilean agricultural authority. Check for regulated species."
        },
        "INIA_Chile": {
            "url": "https://www.inia.cl/",
            "provides": ["local_research", "control_recommendations", "regional_distribution"],
            "notes": "Chilean agricultural research institute. Local agronomic context."
        }
    },
    "images": {
        "iNaturalist": {
            "url": "https://www.inaturalist.org/",
            "provides": ["photos", "distribution_maps", "community_identifications"],
            "notes": "Search species for verified photos. Check Chilean observations."
        },
        "PlantNet": {
            "url": "https://identify.plantnet.org/",
            "provides": ["photos", "visual_identification"],
            "notes": "Plant identification app database."
        }
    }
}

# Field definitions documentation (included in output JSON)
FIELD_DEFINITIONS = {
    "required": {
        "weed_id": "Unique identifier. Lowercase, underscores, no accents",
        "common_name": "Primary Spanish common name as used by Chilean farmers"
    },
    "taxonomy": {
        "scientific_name": "Latin binomial or 'Genus spp.' | Source: EPPO, GRIN",
        "eppo_code": "5-letter EPPO code | Source: https://gd.eppo.int/search",
        "family": "Botanical family | Source: EPPO, GRIN",
        "genus": "Genus name | Source: EPPO",
        "species": "Species epithet (if known) | Source: EPPO"
    },
    "biology": {
        "life_cycle": "annual | winter_annual | biennial | perennial | Source: CABI, EPPO",
        "weed_type": "grass | broadleaf | sedge | fern | aquatic | Source: morphology",
        "reproduction": "seed | vegetative | both | Source: CABI",
        "seed_longevity_years": "How long seeds persist in soil (number) | Source: CABI",
        "emergence_period": "autumn | spring | autumn-spring | year-round | Source: CABI",
        "growth_habit": "erect | prostrate | climbing | rosette | tufted | Source: CABI"
    },
    "agronomic": {
        "crops_affected": "Array of crops where problematic | Source: local knowledge, labels",
        "competition_severity": "low | medium | high | very_high | Source: literature",
        "control_difficulty": "easy | moderate | difficult | very_difficult | Source: agronomist",
        "preferred_soil": "Array: ['arcilloso', 'franco', 'arenoso', 'húmedo'] | Source: CABI",
        "chilean_regions": "Array of Chilean regions | Source: local knowledge"
    },
    "resistance": {
        "resistance_documented": "true | false | Source: weedscience.org",
        "resistant_hrac_groups": "Array of HRAC groups: [1, 2, 9] | Source: weedscience.org",
        "resistance_notes": "Details on resistance cases | Source: weedscience.org",
        "first_resistance_year": "Year first resistance documented | Source: weedscience.org"
    },
    "identification": {
        "synonyms": "Array of alternative common names | Source: EPPO, local knowledge",
        "distinguishing_features": "Key ID features in Spanish | Source: field guides",
        "confusion_species": "Species commonly confused with | Source: agronomist",
        "image_url": "URL to reference image | Source: iNaturalist, EPPO"
    },
    "metadata": {
        "notes": "Any additional context, local observations",
        "data_quality": "verified | partial | phase1_structured | unverified",
        "last_updated": "ISO date: YYYY-MM-DD",
        "contributor": "Who added/verified this entry"
    }
}

# High priority genera (resistance-prone globally)
HIGH_PRIORITY_GENERA = [
    "Lolium", "Avena", "Echinochloa", "Amaranthus", "Conyza", 
    "Raphanus", "Chenopodium", "Sorghum", "Digitaria", "Setaria",
    "Eleusine", "Poa", "Bromus", "Cynodon", "Paspalum", "Phalaris",
    "Alopecurus", "Kochia", "Sonchus", "Lactuca", "Senecio"
]

# Family to weed_type mapping
FAMILY_TO_TYPE = {
    "Poaceae": "grass",
    "Gramineae": "grass",
    "Cyperaceae": "sedge",
    "Juncaceae": "sedge",
    "Alismataceae": "aquatic",
    "Typhaceae": "aquatic",
    "Pontederiaceae": "aquatic",
    "Equisetaceae": "fern",
}

# Genus to Family mapping (comprehensive)
GENUS_TO_FAMILY = {
    # Poaceae (Grasses)
    "Lolium": "Poaceae", "Avena": "Poaceae", "Bromus": "Poaceae", "Poa": "Poaceae",
    "Echinochloa": "Poaceae", "Digitaria": "Poaceae", "Setaria": "Poaceae",
    "Cynodon": "Poaceae", "Paspalum": "Poaceae", "Sorghum": "Poaceae",
    "Hordeum": "Poaceae", "Vulpia": "Poaceae", "Agrostis": "Poaceae",
    "Holcus": "Poaceae", "Panicum": "Poaceae", "Cynosurus": "Poaceae",
    "Briza": "Poaceae", "Arrhenatherum": "Poaceae", "Anthoxanthum": "Poaceae",
    "Phalaris": "Poaceae", "Festuca": "Poaceae", "Dactylis": "Poaceae",
    "Eleusine": "Poaceae", "Secale": "Poaceae", "Triticum": "Poaceae",
    "Zea": "Poaceae", "Oryza": "Poaceae", "Pennisetum": "Poaceae",
    "Cenchrus": "Poaceae", "Eragrostis": "Poaceae", "Distichlis": "Poaceae",
    "Elitrigia": "Poaceae", "Elymus": "Poaceae", "Agropyron": "Poaceae",
    
    # Cyperaceae (Sedges)
    "Cyperus": "Cyperaceae", "Scirpus": "Cyperaceae", "Schoenoplectus": "Cyperaceae",
    "Eleocharis": "Cyperaceae",
    
    # Juncaceae (Rushes)
    "Juncus": "Juncaceae",
    
    # Aquatics
    "Alisma": "Alismataceae", "Sagittaria": "Alismataceae",
    "Typha": "Typhaceae", "Ludwigia": "Onagraceae",
    
    # Equisetaceae
    "Equisetum": "Equisetaceae",
    
    # Amaranthaceae
    "Amaranthus": "Amaranthaceae", "Chenopodium": "Amaranthaceae", "Salsola": "Amaranthaceae",
    
    # Portulacaceae
    "Portulaca": "Portulacaceae", "Calandrina": "Montiaceae",
    
    # Caryophyllaceae
    "Stellaria": "Caryophyllaceae", "Cerastium": "Caryophyllaceae", "Silene": "Caryophyllaceae",
    "Spergula": "Caryophyllaceae", "Polycarpon": "Caryophyllaceae", "Saponaria": "Caryophyllaceae",
    "Scleranthus": "Caryophyllaceae", "Agrostemma": "Caryophyllaceae", "Dianthus": "Caryophyllaceae",
    
    # Polygonaceae
    "Polygonum": "Polygonaceae", "Rumex": "Polygonaceae", "Fallopia": "Polygonaceae",
    
    # Convolvulaceae
    "Convolvulus": "Convolvulaceae", "Ipomoea": "Convolvulaceae", "Calystegia": "Convolvulaceae",
    "Cuscuta": "Convolvulaceae", "Dichondra": "Convolvulaceae",
    
    # Brassicaceae
    "Brassica": "Brassicaceae", "Raphanus": "Brassicaceae", "Sinapis": "Brassicaceae",
    "Capsella": "Brassicaceae", "Cardamine": "Brassicaceae", "Sisymbrium": "Brassicaceae",
    "Cardaria": "Brassicaceae", "Rapistrum": "Brassicaceae", "Hirschfeldia": "Brassicaceae",
    "Coronopus": "Brassicaceae", "Rorippa": "Brassicaceae",
    
    # Fabaceae
    "Vicia": "Fabaceae", "Trifolium": "Fabaceae", "Medicago": "Fabaceae",
    "Melilotus": "Fabaceae", "Lotus": "Fabaceae", "Galega": "Fabaceae",
    "Ulex": "Fabaceae", "Cytisus": "Fabaceae", "Genista": "Fabaceae",
    "Acacia": "Fabaceae", "Astragalus": "Fabaceae", "Teline": "Fabaceae",
    
    # Asteraceae
    "Sonchus": "Asteraceae", "Taraxacum": "Asteraceae", "Cichorium": "Asteraceae",
    "Lactuca": "Asteraceae", "Crepis": "Asteraceae", "Hypochaeris": "Asteraceae",
    "Leontodon": "Asteraceae", "Senecio": "Asteraceae", "Conyza": "Asteraceae",
    "Bidens": "Asteraceae", "Galinsoga": "Asteraceae", "Matricaria": "Asteraceae",
    "Anthemis": "Asteraceae", "Chamomilla": "Asteraceae", "Achillea": "Asteraceae",
    "Leucanthemum": "Asteraceae", "Chrysanthemum": "Asteraceae", "Carduus": "Asteraceae",
    "Cirsium": "Asteraceae", "Silybum": "Asteraceae", "Centaurea": "Asteraceae",
    "Carthamus": "Asteraceae", "Cynara": "Asteraceae", "Xanthium": "Asteraceae",
    "Ambrosia": "Asteraceae", "Helianthus": "Asteraceae", "Solidago": "Asteraceae",
    "Baccharis": "Asteraceae", "Cotula": "Asteraceae", "Picris": "Asteraceae",
    "Lapsana": "Asteraceae", "Arctium": "Asteraceae", "Bellis": "Asteraceae",
    "Coleostephus": "Asteraceae", "Madia": "Asteraceae", "Pluchea": "Asteraceae",
    "Bellardia": "Orobanchaceae",
    
    # Solanaceae
    "Solanum": "Solanaceae", "Datura": "Solanaceae", "Physalis": "Solanaceae",
    "Nicotiana": "Solanaceae", "Cestrum": "Solanaceae",
    
    # Malvaceae
    "Malva": "Malvaceae", "Modiola": "Malvaceae", "Anoda": "Malvaceae",
    "Abutilon": "Malvaceae", "Sida": "Malvaceae",
    
    # Euphorbiaceae
    "Euphorbia": "Euphorbiaceae", "Ricinus": "Euphorbiaceae",
    
    # Geraniaceae
    "Geranium": "Geraniaceae", "Erodium": "Geraniaceae",
    
    # Oxalidaceae
    "Oxalis": "Oxalidaceae",
    
    # Plantaginaceae
    "Plantago": "Plantaginaceae", "Veronica": "Plantaginaceae", "Linaria": "Plantaginaceae",
    "Kickxia": "Plantaginaceae", "Digitalis": "Plantaginaceae",
    
    # Scrophulariaceae
    "Verbascum": "Scrophulariaceae",
    
    # Lamiaceae
    "Lamium": "Lamiaceae", "Prunella": "Lamiaceae", "Mentha": "Lamiaceae",
    "Melissa": "Lamiaceae", "Marrubium": "Lamiaceae", "Stachys": "Lamiaceae",
    
    # Urticaceae
    "Urtica": "Urticaceae", "Parietaria": "Urticaceae",
    
    # Ranunculaceae
    "Ranunculus": "Ranunculaceae",
    
    # Papaveraceae
    "Papaver": "Papaveraceae", "Fumaria": "Papaveraceae", "Eschscholzia": "Papaveraceae",
    "Argemone": "Papaveraceae",
    
    # Primulaceae
    "Anagallis": "Primulaceae",
    
    # Apiaceae
    "Daucus": "Apiaceae", "Conium": "Apiaceae", "Foeniculum": "Apiaceae",
    "Ammi": "Apiaceae", "Apium": "Apiaceae", "Pastinaca": "Apiaceae",
    
    # Onagraceae
    "Oenothera": "Onagraceae", "Epilobium": "Onagraceae",
    
    # Verbenaceae
    "Verbena": "Verbenaceae", "Phyla": "Verbenaceae", "Pitraea": "Verbenaceae",
    
    # Violaceae
    "Viola": "Violaceae",
    
    # Hypericaceae
    "Hypericum": "Hypericaceae",
    
    # Rubiaceae
    "Galium": "Rubiaceae", "Sherardia": "Rubiaceae",

    # Amaryllidaceae
    "Allium": "Amaryllidaceae",
    
    # Rosaceae
    "Rubus": "Rosaceae", "Rosa": "Rosaceae", "Potentilla": "Rosaceae",
    "Acaena": "Rosaceae", "Aphanes": "Rosaceae",
    
    # Boraginaceae
    "Echium": "Boraginaceae", "Heliotropium": "Boraginaceae", "Amsinckia": "Boraginaceae",
    "Cynoglossum": "Boraginaceae", "Plagiobothrys": "Boraginaceae",
    
    # Lythraceae
    "Lythrum": "Lythraceae",
    
    # Molluginaceae
    "Mollugo": "Molluginaceae",
    
    # Other
    "Aristotelia": "Elaeocarpaceae",
    "Lithraea": "Anacardiaceae",
    "Cryptocarya": "Lauraceae",
}

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def extract_genus_species(scientific_name: str) -> tuple:
    """Extract genus and species from scientific name."""
    if not scientific_name:
        return None, None
    
    name = scientific_name.strip()
    
    # Handle subspecies notation
    name = re.sub(r'\s+ssp\.\s+\S+', '', name)
    name = re.sub(r'\s+subsp\.\s+\S+', '', name)
    name = re.sub(r'\s+var\.\s+\S+', '', name)
    
    # Handle "Genus spp." or "Genus sp."
    if re.search(r'\bspp?\.?\s*$', name, re.IGNORECASE):
        genus = name.split()[0]
        return genus, "spp."
    
    parts = name.split()
    if len(parts) >= 2:
        genus = parts[0]
        species = parts[1].lower()
        # Clean species name
        species = re.sub(r'[^a-z-]', '', species)
        return genus, species if species else "spp."
    elif len(parts) == 1:
        return parts[0], None
    
    return None, None


def get_family(genus: str) -> str:
    """Get family from genus lookup."""
    if not genus:
        return None
    return GENUS_TO_FAMILY.get(genus, None)


def get_weed_type(family: str) -> str:
    """Determine weed type from family."""
    if not family:
        return None
    return FAMILY_TO_TYPE.get(family, "broadleaf")


def create_backups():
    """Create timestamped backups of existing output files."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    backup_count = 0
    files_to_backup = [
        OUTPUT_DIR / "chilean_weeds_phase1.json",
        OUTPUT_DIR / "phase1_report.md",
        QUEUE_DIR / "queue_A_high_priority.json",
        QUEUE_DIR / "queue_B_crop_weeds.json",
        QUEUE_DIR / "queue_C_standard.json",
        QUEUE_DIR / "queue_D_verification.json",
    ]

    for file_path in files_to_backup:
        if file_path.exists():
            backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
            backup_path = BACKUP_DIR / backup_name
            shutil.copy2(file_path, backup_path)
            backup_count += 1

    return backup_count, timestamp


def validate_entry(entry: dict, weed_id: str) -> list:
    """Validate a single entry and return list of issues."""
    issues = []

    # Validate weed_type
    weed_type = entry.get("weed_type")
    if weed_type and weed_type not in VALID_WEED_TYPES:
        issues.append(f"{weed_id}: invalid weed_type '{weed_type}'")

    # Validate chilean_regions
    regions = entry.get("chilean_regions", [])
    for region in regions:
        if region not in VALID_CHILEAN_REGIONS:
            issues.append(f"{weed_id}: invalid region '{region}'")

    # Check for missing critical fields
    if not entry.get("scientific_name"):
        issues.append(f"{weed_id}: missing scientific_name")
    if not entry.get("genus"):
        issues.append(f"{weed_id}: missing genus (could not extract)")
    if not entry.get("family"):
        issues.append(f"{weed_id}: missing family (genus not in lookup)")

    return issues


def check_duplicates(weeds: list) -> list:
    """Check for duplicate weed_ids."""
    seen_ids = {}
    duplicates = []

    for entry in weeds:
        weed_id = entry.get("weed_id")
        if weed_id in seen_ids:
            duplicates.append(f"Duplicate weed_id: '{weed_id}' (appears at least twice)")
        seen_ids[weed_id] = True

    return duplicates


def determine_priority(entry: dict, genus: str) -> str:
    """Assign priority queue."""
    # High priority: resistance-prone genera
    if genus in HIGH_PRIORITY_GENERA:
        return "A"
    
    # Verification needed: uncertain taxonomy
    sci_name = entry.get("scientific_name", "")
    if not sci_name or "?" in sci_name:
        return "D"
    
    # Check for genus-level entries
    _, species = extract_genus_species(sci_name)
    if species == "spp." or species is None:
        # Still could be important
        if genus and get_family(genus) == "Poaceae":
            return "B"  # Grasses are generally important
        return "C"
    
    # Crop weeds (has includes_species or known crop impact)
    if entry.get("includes_species") or entry.get("crops_affected"):
        return "B"
    
    # Standard processing
    return "C"


# =============================================================================
# MAIN PROCESSING
# =============================================================================

def process_phase1():
    """Main Phase 1 processing function."""
    
    print("=" * 70)
    print("AGROIA Weed Taxonomy - Phase 1: Data Consolidation")
    print("=" * 70)

    # Create backups of existing outputs
    print("\n[0/7] Creating backups of existing outputs...")
    backup_count, backup_timestamp = create_backups()
    if backup_count > 0:
        print(f"       ✓ Backed up {backup_count} files to data/backups/ ({backup_timestamp})")
    else:
        print("       ✓ No existing files to backup (first run)")

    # Load input
    print(f"\n[1/7] Loading input file...")
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    weeds = data.get("weeds", [])
    print(f"       ✓ Loaded {len(weeds)} entries from {INPUT_FILE.name}")
    
    # Initialize queues and statistics
    queues = {"A": [], "B": [], "C": [], "D": []}
    families_found = {}
    weed_types_found = {}
    validation_issues = []
    spp_entries = []  # Track genus-only entries needing taxonomic verification

    # Process each entry
    print("\n[2/7] Processing entries...")
    processed_weeds = []
    
    for i, entry in enumerate(weeds):
        weed_id = entry.get("weed_id", f"unknown_{i}")
        sci_name = entry.get("scientific_name", "")
        
        # Extract taxonomy
        genus, species = extract_genus_species(sci_name)
        family = get_family(genus)
        weed_type = get_weed_type(family)
        
        # Track statistics
        if family:
            families_found[family] = families_found.get(family, 0) + 1
        if weed_type:
            weed_types_found[weed_type] = weed_types_found.get(weed_type, 0) + 1
        
        # Build structured entry (aligned with definitive template)
        alt_names = entry.get("alternative_names", [])
        tax_synonyms = entry.get("taxonomic_synonyms", [])

        enriched = {
            # Core identifiers
            "weed_id": weed_id,
            "common_name": entry.get("common_name"),

            # Taxonomy
            "scientific_name": sci_name,
            "eppo_code": None,  # Phase 2: from EPPO
            "family": family,
            "genus": genus,
            "species": species,
            "needs_taxonomic_verification": species == "spp." or species is None,

            # Biology
            "life_cycle": None,  # Phase 2: annual|winter_annual|biennial|perennial
            "weed_type": weed_type,
            "reproduction": None,  # Phase 2: seed|vegetative|both
            "seed_longevity_years": None,  # Phase 2: from CABI
            "emergence_period": None,  # Phase 2: autumn|spring|autumn-spring|year-round
            "growth_habit": None,  # Phase 2: erect|prostrate|climbing|rosette|tufted

            # Agronomic
            "crops_affected": entry.get("crops_affected", []),
            "competition_severity": None,  # Phase 2: low|medium|high|very_high
            "control_difficulty": None,  # Phase 2: easy|moderate|difficult|very_difficult
            "preferred_soil": [],  # Phase 2: from CABI
            "chilean_regions": entry.get("chilean_regions", []),

            # Resistance
            "resistance_documented": None,  # Phase 2: true|false from weedscience.org
            "resistant_hrac_groups": [],  # Phase 2: from weedscience.org
            "resistance_notes": None,  # Phase 2
            "first_resistance_year": None,  # Phase 2: from weedscience.org

            # Identification
            "synonyms": list(set(alt_names + tax_synonyms)),  # Combined list
            "distinguishing_features": None,  # Phase 2: Spanish description
            "confusion_species": [],  # Phase 2
            "image_url": None,  # Phase 2: from iNaturalist/EPPO

            # Legacy fields (from input)
            "alternative_names": alt_names,
            "taxonomic_synonyms": tax_synonyms,
            "includes_species": entry.get("includes_species", []),

            # Metadata
            "notes": entry.get("notes"),
            "data_quality": "phase1_structured",
            "last_updated": datetime.now().strftime("%Y-%m-%d"),
            "contributor": None,  # Phase 2
            "source": entry.get("source", "unknown"),
            "enrichment_status": "phase1_complete"
        }
        
        processed_weeds.append(enriched)

        # Track spp. entries for taxonomic verification report
        if species == "spp." or species is None:
            spp_entries.append({
                "weed_id": weed_id,
                "common_name": entry.get("common_name"),
                "scientific_name": sci_name,
                "genus": genus,
                "family": family
            })

        # Validate entry
        issues = validate_entry(enriched, weed_id)
        validation_issues.extend(issues)

        # Assign to priority queue
        priority = determine_priority(entry, genus)
        queues[priority].append({
            "weed_id": weed_id,
            "common_name": entry.get("common_name"),
            "scientific_name": sci_name,
            "genus": genus,
            "family": family,
            "weed_type": weed_type,
            "priority_reason": {
                "A": "resistance_prone_genus",
                "B": "crop_weed_or_grass",
                "C": "standard",
                "D": "needs_verification"
            }[priority]
        })
        
        # Progress
        if (i + 1) % 50 == 0:
            print(f"       Processing... {i + 1}/{len(weeds)}")
    
    print(f"       ✓ Processed {len(weeds)} entries")

    # Check for duplicates
    duplicates = check_duplicates(processed_weeds)
    validation_issues.extend(duplicates)

    # Report validation results
    if validation_issues:
        print(f"       ⚠ Found {len(validation_issues)} validation issue(s)")
    else:
        print("       ✓ All entries passed validation")

    # Create output directories
    print("\n[3/7] Creating output directories...")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    print("       ✓ Directories ready")
    
    # Save Phase 1 database
    print("\n[4/7] Saving Phase 1 database...")
    output_data = {
        "_metadata": {
            "description": "AgroIA Weed Taxonomy - Chilean Agricultural Weeds Database",
            "version": "3.0.0-phase1",
            "created": datetime.now().strftime("%Y-%m-%d"),
            "author": "AgroIA / INIA Chile",
            "source_file": "chilean_weeds_enriched_v2.json",
            "total_weeds": len(processed_weeds),
            "unique_families": len(families_found),
            "entries_with_family": sum(1 for w in processed_weeds if w['family']),
            "genus_only_entries": len(spp_entries),
            "validation_issues": len(validation_issues),
            "status": "PHASE1_COMPLETE",
            "next_step": "Run Phase 2 enrichment by queue priority"
        },
        "_data_sources": DATA_SOURCES,
        "_field_definitions": FIELD_DEFINITIONS,
        "_statistics": {
            "by_family": dict(sorted(families_found.items(), key=lambda x: -x[1])),
            "by_weed_type": weed_types_found,
            "by_queue": {q: len(v) for q, v in queues.items()}
        },
        "_genus_only_entries": spp_entries,
        "_validation_issues": validation_issues,
        "weeds": processed_weeds
    }
    
    output_file = OUTPUT_DIR / "chilean_weeds_phase1.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    print(f"       ✓ Saved to {output_file.name}")
    
    # Save work queues
    print("\n[5/7] Saving work queues...")
    queue_info = {
        "A": ("queue_A_high_priority", "High priority - resistance-prone genera (Lolium, Avena, Echinochloa, etc.)"),
        "B": ("queue_B_crop_weeds", "Crop weeds - grasses and known agricultural impact"),
        "C": ("queue_C_standard", "Standard processing - verified taxonomy"),
        "D": ("queue_D_verification", "Verification needed - uncertain or missing taxonomy")
    }
    
    for q_id, (filename, description) in queue_info.items():
        queue_data = {
            "_metadata": {
                "queue_id": q_id,
                "description": description,
                "total_entries": len(queues[q_id]),
                "status": "pending",
                "created": datetime.now().strftime("%Y-%m-%d")
            },
            "entries": sorted(queues[q_id], key=lambda x: x.get("scientific_name", ""))
        }
        
        queue_file = QUEUE_DIR / f"{filename}.json"
        with open(queue_file, 'w', encoding='utf-8') as f:
            json.dump(queue_data, f, ensure_ascii=False, indent=2)
        
        print(f"       Queue {q_id}: {len(queues[q_id]):3d} entries → {filename}.json")
    
    # Generate report
    print("\n[6/7] Generating Phase 1 report...")
    
    report = f"""# AGROIA Weed Taxonomy - Phase 1 Report
**Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M")}

---

## Executive Summary

Phase 1 consolidation processed **{len(processed_weeds)} weed entries** from the Chilean agricultural weed database. Data has been structured, classified by family and weed type, and organized into priority queues for Phase 2 enrichment.

---

## Statistics

### Overall
| Metric | Count |
|--------|------:|
| Total entries | {len(processed_weeds)} |
| Entries with family assigned | {sum(1 for w in processed_weeds if w['family'])} |
| Unique families | {len(families_found)} |
| Weed types classified | {sum(1 for w in processed_weeds if w['weed_type'])} |
| With alternative names | {sum(1 for w in processed_weeds if w['alternative_names'])} |
| With taxonomic synonyms | {sum(1 for w in processed_weeds if w['taxonomic_synonyms'])} |
| Genus-level only (spp.) | {sum(1 for w in processed_weeds if w['species'] == 'spp.')} |

### Work Queues
| Queue | Priority | Entries | Description |
|:-----:|:---------|--------:|:------------|
| **A** | HIGH | {len(queues['A'])} | Resistance-prone genera |
| **B** | MEDIUM | {len(queues['B'])} | Crop weeds & grasses |
| **C** | STANDARD | {len(queues['C'])} | Standard processing |
| **D** | VERIFY | {len(queues['D'])} | Needs identification |

---

## Family Distribution (Top 15)

| Family | Count | Type |
|--------|------:|:-----|
"""
    
    for fam, count in sorted(families_found.items(), key=lambda x: -x[1])[:15]:
        wt = FAMILY_TO_TYPE.get(fam, "broadleaf")
        report += f"| {fam} | {count} | {wt} |\n"
    
    report += f"""
---

## Weed Type Distribution

| Type | Count | Percentage |
|------|------:|-----------:|
"""
    
    total = len(processed_weeds)
    for wt, count in sorted(weed_types_found.items(), key=lambda x: -x[1]):
        pct = (count / total) * 100
        report += f"| {wt} | {count} | {pct:.1f}% |\n"
    
    # Add unknown count
    unknown = total - sum(weed_types_found.values())
    if unknown > 0:
        report += f"| unknown | {unknown} | {(unknown/total)*100:.1f}% |\n"
    
    report += f"""
---

## Queue A: High Priority Species (First {min(20, len(queues['A']))})

These genera have documented resistance globally and should be prioritized for resistance status verification.

| Scientific Name | Common Name | Family |
|-----------------|-------------|--------|
"""
    
    for entry in queues['A'][:20]:
        report += f"| {entry.get('scientific_name', 'N/A')} | {entry.get('common_name', 'N/A')} | {entry.get('family', 'N/A')} |\n"
    
    if len(queues['A']) > 20:
        report += f"\n*...and {len(queues['A']) - 20} more entries*\n"
    
    report += f"""
---

## Queue D: Verification Needed (All {len(queues['D'])} entries)

These entries need taxonomic verification before enrichment.

| Weed ID | Common Name | Current Scientific Name |
|---------|-------------|------------------------|
"""
    
    for entry in queues['D']:
        report += f"| {entry.get('weed_id', 'N/A')} | {entry.get('common_name', 'N/A')} | {entry.get('scientific_name', 'N/A') or '❓ Missing'} |\n"

    # Add genus-only entries section
    report += f"""
---

## Genus-Only Entries (Taxonomic Verification Recommended)

These {len(spp_entries)} entries have only genus-level identification (spp.) and may need species-level verification in Phase 2.

| Weed ID | Common Name | Scientific Name | Family |
|---------|-------------|-----------------|--------|
"""
    for entry in sorted(spp_entries, key=lambda x: x.get('scientific_name', ''))[:20]:
        report += f"| {entry.get('weed_id', 'N/A')} | {entry.get('common_name', 'N/A')} | {entry.get('scientific_name', 'N/A')} | {entry.get('family', 'N/A')} |\n"

    if len(spp_entries) > 20:
        report += f"\n*...and {len(spp_entries) - 20} more entries (see `_genus_only_entries` in JSON)*\n"

    # Add validation issues section
    report += f"""
---

## Validation Summary

"""
    if validation_issues:
        report += f"⚠ **{len(validation_issues)} issue(s) found:**\n\n"
        for issue in validation_issues[:20]:
            report += f"- {issue}\n"
        if len(validation_issues) > 20:
            report += f"\n*...and {len(validation_issues) - 20} more issues (see `_validation_issues` in JSON)*\n"
    else:
        report += "✓ All entries passed validation checks.\n"

    report += """
---

## Files Generated

| File | Description |
|------|-------------|
| `data/output/chilean_weeds_phase1.json` | Complete structured database |
| `data/queues/queue_A_high_priority.json` | High priority queue |
| `data/queues/queue_B_crop_weeds.json` | Crop weeds queue |
| `data/queues/queue_C_standard.json` | Standard queue |
| `data/queues/queue_D_verification.json` | Verification queue |

---

## Next Steps

### Immediate (Phase 2 Preparation)
1. Review **Queue D** entries for missing/incorrect scientific names
2. Review **genus-only entries** (spp.) for possible species-level identification
3. Verify high-priority genera are correctly assigned
4. Address any validation issues listed above

### Phase 2 Sessions (Sequential)
1. **Session 1-2**: Process Queue A (EPPO verification + resistance check)
2. **Session 3-5**: Process Queue B (biology + crop associations)
3. **Session 6-8**: Process Queue C (basic enrichment)
4. **Session 9**: Final verification and quality check

### Data Sources for Phase 2
- **EPPO**: `site:gd.eppo.int` - taxonomy verification, EPPO codes
- **Weedscience.org**: `site:weedscience.org` - resistance cases
- **CABI ISC**: Biology, life cycle, distribution
- **Local knowledge**: Chilean regions, crop associations

---

*Report generated by Phase 1 consolidation script*
"""
    
    report_file = OUTPUT_DIR / "phase1_report.md"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"       ✓ Report saved to {report_file.name}")
    
    # Final summary
    print("\n" + "=" * 70)
    print("PHASE 1 COMPLETE")
    print("=" * 70)
    print(f"""
Summary:
  • Total entries processed: {len(processed_weeds)}
  • Families assigned: {sum(1 for w in processed_weeds if w['family'])} ({sum(1 for w in processed_weeds if w['family'])/len(processed_weeds)*100:.1f}%)
  • Weed types classified: {sum(1 for w in processed_weeds if w['weed_type'])} ({sum(1 for w in processed_weeds if w['weed_type'])/len(processed_weeds)*100:.1f}%)
  • Genus-only (spp.): {len(spp_entries)} entries need taxonomic verification
  • Validation issues: {len(validation_issues)}

Queue Distribution:
  • Queue A (high priority):  {len(queues['A']):3d} entries
  • Queue B (crop weeds):     {len(queues['B']):3d} entries
  • Queue C (standard):       {len(queues['C']):3d} entries
  • Queue D (verification):   {len(queues['D']):3d} entries

Output Files:
  • {OUTPUT_DIR / 'chilean_weeds_phase1.json'}
  • {OUTPUT_DIR / 'phase1_report.md'}
  • {QUEUE_DIR}/queue_*.json (4 files)
  • {BACKUP_DIR}/ (backups of previous run)

Next: Review phase1_report.md and start Phase 2 with Queue A
""")


if __name__ == "__main__":
    process_phase1()
