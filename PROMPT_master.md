# AGROIA Weed Taxonomy Enrichment Project
## Master Prompt for Cursor/Claude Code

---

## PROJECT OVERVIEW

**Objective**: Systematically enrich 284 Chilean agricultural weed species with verified taxonomic, biological, and agronomic data for the AgroIA decision support system.

**Input**: `chilean_weeds_enriched_v2.json` (284 entries with common names, scientific names, and Chilean synonyms from Kogan & Alister 2018)

**Output**: `chilean_weeds_complete_v3.json` (fully enriched database following AgroIA schema)

---

## PHASE 1: Data Consolidation & Structuring (TODAY)

### Objective
Process existing data into clean, structured format ready for enrichment.

### Tasks

#### 1.1 Load and Validate Current Database
```python
# Load chilean_weeds_enriched_v2.json
# Validate JSON structure
# Report: total entries, entries with alternative_names, entries with taxonomic_synonyms
```

#### 1.2 Normalize Scientific Names
For each entry:
- Extract genus from scientific_name
- Extract species epithet (or mark as "spp." for genus-level entries)
- Flag entries needing taxonomic verification (entries with "spp.", "sp.", or uncertain names)

#### 1.3 Classify Weed Types (from known taxonomy)
Using family information, pre-classify:
- **Poaceae** → `weed_type: "grass"`
- **Cyperaceae** → `weed_type: "sedge"`
- **Asteraceae, Brassicaceae, Fabaceae, etc.** → `weed_type: "broadleaf"`
- **Equisetaceae** → `weed_type: "fern"`
- **Alismataceae, Typhaceae** → `weed_type: "aquatic"`

#### 1.4 Pre-populate Known Data
From existing database knowledge, pre-fill:
- `family` (from scientific name patterns)
- `genus` (extracted from scientific_name)
- `species` (extracted from scientific_name)
- `weed_type` (from family classification)

#### 1.5 Generate Work Queues
Create priority lists:
- **Queue A - High Priority (resistance-prone)**: Lolium, Avena, Echinochloa, Amaranthus, Conyza, Raphanus
- **Queue B - Major crop weeds**: Common in cereals, legumes, rice
- **Queue C - Standard processing**: All remaining species
- **Queue D - Verification needed**: Uncertain taxonomy, missing scientific names

#### 1.6 Output Phase 1 Results
```
/output/
  ├── chilean_weeds_phase1.json          # Structured database
  ├── queue_A_high_priority.json         # 30-40 species
  ├── queue_B_crop_weeds.json            # 80-100 species
  ├── queue_C_standard.json              # 100-120 species
  ├── queue_D_verification.json          # Species needing ID
  └── phase1_report.md                   # Summary statistics
```

---

## PHASE 2: Systematic Enrichment (SUBSEQUENT SESSIONS)

### Session Structure
Each session processes ONE queue (or portion thereof):
1. Load queue JSON
2. For each species, query data sources
3. Update master database
4. Save progress after each batch of 20 species

### Data Sources Priority

| Source | Data Retrieved | Method |
|--------|---------------|--------|
| EPPO Global Database | eppo_code, family, accepted_name, distribution | Web search |
| Weedscience.org | resistance_documented, resistant_hrac_groups, first_resistance_year | Web search |
| CABI ISC | life_cycle, reproduction, emergence_period, growth_habit | Web search |
| Local knowledge | crops_affected, chilean_regions, competition_severity | Pre-populated |

### Enrichment Template per Species
```json
{
  "weed_id": "from_existing",
  "common_name": "from_existing",
  "alternative_names": ["from_existing"],
  "scientific_name": "VERIFY_OR_KEEP",
  "taxonomic_synonyms": ["from_existing"],
  
  "eppo_code": "TO_FILL",
  "family": "TO_FILL_OR_VERIFY",
  "genus": "EXTRACT",
  "species": "EXTRACT",
  
  "life_cycle": "TO_FILL",
  "weed_type": "PRE_CLASSIFIED",
  "reproduction": "TO_FILL",
  
  "resistance_documented": "TO_CHECK",
  "resistant_hrac_groups": [],
  
  "crops_affected": [],
  "chilean_regions": [],
  
  "data_quality": "partial|verified",
  "enrichment_status": "phase1|phase2_queued|phase2_complete",
  "last_updated": "ISO_DATE"
}
```

---

## FILE STRUCTURE FOR CURSOR PROJECT

```
agroia-weed-taxonomy/
│
├── README.md                           # Project documentation
├── PROMPT_master.md                    # This file
│
├── data/
│   ├── input/
│   │   └── chilean_weeds_enriched_v2.json    # Starting database
│   │
│   ├── reference/
│   │   ├── hrac_groups.json                  # HRAC classification reference
│   │   ├── plant_families.json               # Family → weed_type mapping
│   │   ├── chilean_regions.json              # Region codes
│   │   └── known_resistance_chile.json       # Pre-verified resistance cases
│   │
│   ├── queues/
│   │   ├── queue_A_high_priority.json
│   │   ├── queue_B_crop_weeds.json
│   │   ├── queue_C_standard.json
│   │   └── queue_D_verification.json
│   │
│   └── output/
│       ├── chilean_weeds_phase1.json         # After Phase 1
│       ├── chilean_weeds_phase2_partial.json # Work in progress
│       └── chilean_weeds_complete_v3.json    # Final output
│
├── scripts/
│   ├── phase1_consolidate.py           # Phase 1 processing
│   ├── phase2_enrich.py                # Phase 2 enrichment logic
│   ├── validate_json.py                # Schema validation
│   └── generate_report.py              # Statistics and reporting
│
├── logs/
│   ├── phase1_log.md
│   ├── phase2_sessions/
│   │   ├── session_001.md
│   │   ├── session_002.md
│   │   └── ...
│   └── errors.md
│
└── docs/
    ├── schema_v3.json                  # Target JSON schema
    ├── data_sources.md                 # How to query each source
    └── workflow.md                     # Step-by-step instructions
```

---

## PHASE 1 SCRIPT: phase1_consolidate.py

```python
#!/usr/bin/env python3
"""
AGROIA Weed Taxonomy - Phase 1: Data Consolidation
Processes chilean_weeds_enriched_v2.json into structured format with work queues.
"""

import json
import re
from datetime import datetime
from pathlib import Path

# =============================================================================
# CONFIGURATION
# =============================================================================

INPUT_FILE = "data/input/chilean_weeds_enriched_v2.json"
OUTPUT_DIR = Path("data/output")
QUEUE_DIR = Path("data/queues")

# Family to weed_type mapping
FAMILY_CLASSIFICATION = {
    # Grasses
    "Poaceae": "grass",
    "Gramineae": "grass",
    
    # Sedges
    "Cyperaceae": "sedge",
    "Juncaceae": "sedge",
    
    # Aquatics
    "Alismataceae": "aquatic",
    "Typhaceae": "aquatic",
    "Pontederiaceae": "aquatic",
    
    # Ferns and allies
    "Equisetaceae": "fern",
    
    # Everything else is broadleaf
    "DEFAULT": "broadleaf"
}

# High priority genera (resistance-prone)
HIGH_PRIORITY_GENERA = [
    "Lolium", "Avena", "Echinochloa", "Amaranthus", "Conyza", 
    "Raphanus", "Chenopodium", "Sorghum", "Digitaria", "Setaria",
    "Eleusine", "Poa", "Bromus", "Cynodon", "Paspalum"
]

# Known families (for pre-classification)
KNOWN_FAMILIES = {
    "Lolium": "Poaceae",
    "Avena": "Poaceae",
    "Bromus": "Poaceae",
    "Poa": "Poaceae",
    "Echinochloa": "Poaceae",
    "Digitaria": "Poaceae",
    "Setaria": "Poaceae",
    "Cynodon": "Poaceae",
    "Paspalum": "Poaceae",
    "Sorghum": "Poaceae",
    "Hordeum": "Poaceae",
    "Vulpia": "Poaceae",
    "Agrostis": "Poaceae",
    "Holcus": "Poaceae",
    "Panicum": "Poaceae",
    "Cynosurus": "Poaceae",
    "Briza": "Poaceae",
    "Arrhenatherum": "Poaceae",
    "Anthoxanthum": "Poaceae",
    "Phalaris": "Poaceae",
    "Festuca": "Poaceae",
    "Dactylis": "Poaceae",
    "Eleusine": "Poaceae",
    "Cyperus": "Cyperaceae",
    "Scirpus": "Cyperaceae",
    "Schoenoplectus": "Cyperaceae",
    "Eleocharis": "Cyperaceae",
    "Juncus": "Juncaceae",
    "Alisma": "Alismataceae",
    "Sagittaria": "Alismataceae",
    "Typha": "Typhaceae",
    "Equisetum": "Equisetaceae",
    "Amaranthus": "Amaranthaceae",
    "Chenopodium": "Amaranthaceae",
    "Salsola": "Amaranthaceae",
    "Portulaca": "Portulacaceae",
    "Stellaria": "Caryophyllaceae",
    "Cerastium": "Caryophyllaceae",
    "Silene": "Caryophyllaceae",
    "Spergula": "Caryophyllaceae",
    "Polygonum": "Polygonaceae",
    "Rumex": "Polygonaceae",
    "Fallopia": "Polygonaceae",
    "Convolvulus": "Convolvulaceae",
    "Ipomoea": "Convolvulaceae",
    "Calystegia": "Convolvulaceae",
    "Cuscuta": "Convolvulaceae",
    "Dichondra": "Convolvulaceae",
    "Brassica": "Brassicaceae",
    "Raphanus": "Brassicaceae",
    "Sinapis": "Brassicaceae",
    "Capsella": "Brassicaceae",
    "Cardamine": "Brassicaceae",
    "Sisymbrium": "Brassicaceae",
    "Cardaria": "Brassicaceae",
    "Rapistrum": "Brassicaceae",
    "Hirschfeldia": "Brassicaceae",
    "Coronopus": "Brassicaceae",
    "Rorippa": "Brassicaceae",
    "Vicia": "Fabaceae",
    "Trifolium": "Fabaceae",
    "Medicago": "Fabaceae",
    "Melilotus": "Fabaceae",
    "Lotus": "Fabaceae",
    "Galega": "Fabaceae",
    "Ulex": "Fabaceae",
    "Cytisus": "Fabaceae",
    "Genista": "Fabaceae",
    "Acacia": "Fabaceae",
    "Astragalus": "Fabaceae",
    "Sonchus": "Asteraceae",
    "Taraxacum": "Asteraceae",
    "Cichorium": "Asteraceae",
    "Lactuca": "Asteraceae",
    "Crepis": "Asteraceae",
    "Hypochaeris": "Asteraceae",
    "Leontodon": "Asteraceae",
    "Senecio": "Asteraceae",
    "Conyza": "Asteraceae",
    "Bidens": "Asteraceae",
    "Galinsoga": "Asteraceae",
    "Matricaria": "Asteraceae",
    "Anthemis": "Asteraceae",
    "Chamomilla": "Asteraceae",
    "Achillea": "Asteraceae",
    "Leucanthemum": "Asteraceae",
    "Chrysanthemum": "Asteraceae",
    "Carduus": "Asteraceae",
    "Cirsium": "Asteraceae",
    "Silybum": "Asteraceae",
    "Centaurea": "Asteraceae",
    "Carthamus": "Asteraceae",
    "Cynara": "Asteraceae",
    "Xanthium": "Asteraceae",
    "Ambrosia": "Asteraceae",
    "Helianthus": "Asteraceae",
    "Solidago": "Asteraceae",
    "Baccharis": "Asteraceae",
    "Cotula": "Asteraceae",
    "Picris": "Asteraceae",
    "Lapsana": "Asteraceae",
    "Arctium": "Asteraceae",
    "Bellis": "Asteraceae",
    "Coleostephus": "Asteraceae",
    "Madia": "Asteraceae",
    "Pluchea": "Asteraceae",
    "Solanum": "Solanaceae",
    "Datura": "Solanaceae",
    "Physalis": "Solanaceae",
    "Nicotiana": "Solanaceae",
    "Cestrum": "Solanaceae",
    "Malva": "Malvaceae",
    "Modiola": "Malvaceae",
    "Anoda": "Malvaceae",
    "Abutilon": "Malvaceae",
    "Sida": "Malvaceae",
    "Euphorbia": "Euphorbiaceae",
    "Ricinus": "Euphorbiaceae",
    "Geranium": "Geraniaceae",
    "Erodium": "Geraniaceae",
    "Oxalis": "Oxalidaceae",
    "Plantago": "Plantaginaceae",
    "Veronica": "Plantaginaceae",
    "Linaria": "Plantaginaceae",
    "Kickxia": "Plantaginaceae",
    "Digitalis": "Plantaginaceae",
    "Verbascum": "Scrophulariaceae",
    "Lamium": "Lamiaceae",
    "Prunella": "Lamiaceae",
    "Mentha": "Lamiaceae",
    "Melissa": "Lamiaceae",
    "Marrubium": "Lamiaceae",
    "Stachys": "Lamiaceae",
    "Urtica": "Urticaceae",
    "Parietaria": "Urticaceae",
    "Ranunculus": "Ranunculaceae",
    "Papaver": "Papaveraceae",
    "Fumaria": "Papaveraceae",
    "Eschscholzia": "Papaveraceae",
    "Argemone": "Papaveraceae",
    "Anagallis": "Primulaceae",
    "Daucus": "Apiaceae",
    "Conium": "Apiaceae",
    "Foeniculum": "Apiaceae",
    "Ammi": "Apiaceae",
    "Apium": "Apiaceae",
    "Pastinaca": "Apiaceae",
    "Oenothera": "Onagraceae",
    "Epilobium": "Onagraceae",
    "Ludwigia": "Onagraceae",
    "Verbena": "Verbenaceae",
    "Phyla": "Verbenaceae",
    "Viola": "Violaceae",
    "Hypericum": "Hypericaceae",
    "Calandrina": "Montiaceae",
    "Galium": "Rubiaceae",
    "Sherardia": "Rubiaceae",
    "Rubus": "Rosaceae",
    "Rosa": "Rosaceae",
    "Potentilla": "Rosaceae",
    "Acaena": "Rosaceae",
    "Aphanes": "Rosaceae",
    "Echium": "Boraginaceae",
    "Heliotropium": "Boraginaceae",
    "Amsinckia": "Boraginaceae",
    "Cynoglossum": "Boraginaceae",
    "Plagiobothrys": "Boraginaceae",
    "Lythrum": "Lythraceae",
    "Mollugo": "Molluginaceae",
    "Polycarpon": "Caryophyllaceae",
    "Saponaria": "Caryophyllaceae",
    "Scleranthus": "Caryophyllaceae",
    "Agrostemma": "Caryophyllaceae",
    "Dianthus": "Caryophyllaceae",
    "Bellardia": "Orobanchaceae",
    "Aristotelia": "Elaeocarpaceae",
    "Lithraea": "Anacardiaceae",
    "Cryptocarya": "Lauraceae"
}

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def extract_genus_species(scientific_name: str) -> tuple:
    """Extract genus and species from scientific name."""
    if not scientific_name:
        return None, None
    
    # Clean the name
    name = scientific_name.strip()
    
    # Handle "Genus spp." or "Genus sp."
    if " spp." in name.lower() or " sp." in name.lower():
        genus = name.split()[0]
        return genus, "spp."
    
    # Handle subspecies: "Genus species ssp. subspecies"
    parts = name.split()
    if len(parts) >= 2:
        genus = parts[0]
        species = parts[1].lower()
        return genus, species
    elif len(parts) == 1:
        return parts[0], None
    
    return None, None


def classify_weed_type(family: str) -> str:
    """Determine weed_type from family."""
    if not family:
        return None
    return FAMILY_CLASSIFICATION.get(family, FAMILY_CLASSIFICATION["DEFAULT"])


def get_family_from_genus(genus: str) -> str:
    """Look up family from genus."""
    if not genus:
        return None
    return KNOWN_FAMILIES.get(genus, None)


def determine_priority(entry: dict, genus: str) -> str:
    """Assign priority queue based on genus and characteristics."""
    if genus in HIGH_PRIORITY_GENERA:
        return "A"
    
    # Check if it's a known crop weed
    crops = entry.get("crops_affected", [])
    if crops:
        return "B"
    
    # Check if scientific name needs verification
    sci_name = entry.get("scientific_name", "")
    if not sci_name or "spp." in sci_name or "sp." in sci_name or "?" in sci_name:
        return "D"
    
    return "C"


# =============================================================================
# MAIN PROCESSING
# =============================================================================

def process_phase1():
    """Main Phase 1 processing function."""
    
    print("=" * 60)
    print("AGROIA Weed Taxonomy - Phase 1: Data Consolidation")
    print("=" * 60)
    
    # Load input
    print(f"\n[1/6] Loading {INPUT_FILE}...")
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    weeds = data.get("weeds", [])
    print(f"       Loaded {len(weeds)} entries")
    
    # Initialize queues
    queues = {"A": [], "B": [], "C": [], "D": []}
    
    # Process each entry
    print("\n[2/6] Processing entries...")
    processed_weeds = []
    
    for i, entry in enumerate(weeds):
        # Extract genus and species
        sci_name = entry.get("scientific_name", "")
        genus, species = extract_genus_species(sci_name)
        
        # Get or infer family
        family = entry.get("family") or get_family_from_genus(genus)
        
        # Classify weed type
        weed_type = classify_weed_type(family)
        
        # Build enriched entry
        enriched = {
            # Identifiers
            "weed_id": entry.get("weed_id"),
            "common_name": entry.get("common_name"),
            "alternative_names": entry.get("alternative_names", []),
            
            # Taxonomy
            "scientific_name": sci_name,
            "taxonomic_synonyms": entry.get("taxonomic_synonyms", []),
            "genus": genus,
            "species": species,
            "family": family,
            "eppo_code": None,  # To fill in Phase 2
            
            # Classification
            "weed_type": weed_type,
            "life_cycle": None,  # To fill in Phase 2
            "reproduction": None,  # To fill in Phase 2
            
            # Resistance (to verify in Phase 2)
            "resistance_documented": None,
            "resistant_hrac_groups": [],
            
            # Agronomic (to fill in Phase 2)
            "crops_affected": entry.get("crops_affected", []),
            "chilean_regions": entry.get("chilean_regions", []),
            
            # Metadata
            "source": entry.get("source", "unknown"),
            "includes_species": entry.get("includes_species", []),
            "notes": entry.get("notes"),
            "data_quality": "phase1_structured",
            "enrichment_status": "phase1_complete",
            "last_updated": datetime.now().strftime("%Y-%m-%d")
        }
        
        processed_weeds.append(enriched)
        
        # Assign to queue
        priority = determine_priority(entry, genus)
        queues[priority].append({
            "weed_id": enriched["weed_id"],
            "common_name": enriched["common_name"],
            "scientific_name": enriched["scientific_name"],
            "genus": genus,
            "family": family,
            "priority": priority
        })
        
        # Progress indicator
        if (i + 1) % 50 == 0:
            print(f"       Processed {i + 1}/{len(weeds)} entries...")
    
    print(f"       Completed processing {len(weeds)} entries")
    
    # Create output directories
    print("\n[3/6] Creating output directories...")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    
    # Save Phase 1 output
    print("\n[4/6] Saving Phase 1 database...")
    output_data = {
        "_metadata": {
            "description": "AgroIA Weed Taxonomy - Phase 1 Structured Database",
            "version": "2.1.0-phase1",
            "created": datetime.now().strftime("%Y-%m-%d"),
            "total_weeds": len(processed_weeds),
            "status": "PHASE1_COMPLETE",
            "next_step": "Run Phase 2 enrichment sessions"
        },
        "weeds": processed_weeds
    }
    
    with open(OUTPUT_DIR / "chilean_weeds_phase1.json", 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    # Save queues
    print("\n[5/6] Saving work queues...")
    queue_names = {
        "A": "queue_A_high_priority",
        "B": "queue_B_crop_weeds", 
        "C": "queue_C_standard",
        "D": "queue_D_verification"
    }
    
    for q_id, q_name in queue_names.items():
        queue_data = {
            "_metadata": {
                "queue": q_id,
                "description": {
                    "A": "High priority - resistance-prone genera",
                    "B": "Crop weeds - known agricultural impact",
                    "C": "Standard processing",
                    "D": "Verification needed - uncertain taxonomy"
                }[q_id],
                "total_entries": len(queues[q_id]),
                "status": "pending"
            },
            "entries": queues[q_id]
        }
        
        with open(QUEUE_DIR / f"{q_name}.json", 'w', encoding='utf-8') as f:
            json.dump(queue_data, f, ensure_ascii=False, indent=2)
        
        print(f"       Queue {q_id}: {len(queues[q_id])} entries")
    
    # Generate report
    print("\n[6/6] Generating Phase 1 report...")
    
    # Statistics
    stats = {
        "total_entries": len(processed_weeds),
        "with_family": sum(1 for w in processed_weeds if w["family"]),
        "with_weed_type": sum(1 for w in processed_weeds if w["weed_type"]),
        "with_alternative_names": sum(1 for w in processed_weeds if w["alternative_names"]),
        "with_taxonomic_synonyms": sum(1 for w in processed_weeds if w["taxonomic_synonyms"]),
        "genus_level_only": sum(1 for w in processed_weeds if w["species"] == "spp."),
        "queues": {q: len(queues[q]) for q in queues}
    }
    
    # Family distribution
    families = {}
    for w in processed_weeds:
        fam = w["family"] or "Unknown"
        families[fam] = families.get(fam, 0) + 1
    
    # Weed type distribution
    weed_types = {}
    for w in processed_weeds:
        wt = w["weed_type"] or "Unknown"
        weed_types[wt] = weed_types.get(wt, 0) + 1
    
    report = f"""# AGROIA Weed Taxonomy - Phase 1 Report
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}

## Summary Statistics

| Metric | Count |
|--------|-------|
| Total entries | {stats['total_entries']} |
| With family assigned | {stats['with_family']} |
| With weed_type classified | {stats['with_weed_type']} |
| With alternative names | {stats['with_alternative_names']} |
| With taxonomic synonyms | {stats['with_taxonomic_synonyms']} |
| Genus-level only (spp.) | {stats['genus_level_only']} |

## Work Queues

| Queue | Description | Entries |
|-------|-------------|---------|
| A | High priority (resistance-prone) | {stats['queues']['A']} |
| B | Crop weeds | {stats['queues']['B']} |
| C | Standard processing | {stats['queues']['C']} |
| D | Verification needed | {stats['queues']['D']} |

## Family Distribution

| Family | Count |
|--------|-------|
"""
    for fam, count in sorted(families.items(), key=lambda x: -x[1])[:20]:
        report += f"| {fam} | {count} |\n"
    
    report += f"""
## Weed Type Distribution

| Type | Count |
|------|-------|
"""
    for wt, count in sorted(weed_types.items(), key=lambda x: -x[1]):
        report += f"| {wt} | {count} |\n"
    
    report += """
## Next Steps

1. **Review Queue D** - Species needing taxonomic verification
2. **Start Phase 2 with Queue A** - High priority resistance-prone species
3. **Continue with Queue B** - Major crop weeds
4. **Complete with Queue C** - Standard species

## Files Generated

- `data/output/chilean_weeds_phase1.json` - Structured database
- `data/queues/queue_A_high_priority.json` - High priority work queue
- `data/queues/queue_B_crop_weeds.json` - Crop weeds queue
- `data/queues/queue_C_standard.json` - Standard processing queue
- `data/queues/queue_D_verification.json` - Verification needed queue
"""
    
    with open(OUTPUT_DIR / "phase1_report.md", 'w', encoding='utf-8') as f:
        f.write(report)
    
    print("\n" + "=" * 60)
    print("PHASE 1 COMPLETE")
    print("=" * 60)
    print(f"\nTotal entries processed: {stats['total_entries']}")
    print(f"Families assigned: {stats['with_family']}")
    print(f"Weed types classified: {stats['with_weed_type']}")
    print(f"\nQueues generated:")
    for q, count in stats['queues'].items():
        print(f"  Queue {q}: {count} entries")
    print(f"\nReport saved to: {OUTPUT_DIR / 'phase1_report.md'}")


if __name__ == "__main__":
    process_phase1()
```

---

## REFERENCE DATA FILES

### data/reference/hrac_groups.json
```json
{
  "hrac_groups": [
    {"group": 1, "moa": "ACCase inhibitors", "herbicides": ["clodinafop", "haloxyfop", "quizalofop", "pinoxaden"], "resistance_risk": "high"},
    {"group": 2, "moa": "ALS inhibitors", "herbicides": ["metsulfuron", "iodosulfuron", "imazapyr", "pyroxsulam"], "resistance_risk": "very_high"},
    {"group": 3, "moa": "Microtubule inhibitors", "herbicides": ["pendimethalin", "trifluralin"], "resistance_risk": "low"},
    {"group": 4, "moa": "Synthetic auxins", "herbicides": ["2,4-D", "MCPA", "dicamba", "fluroxypyr"], "resistance_risk": "low"},
    {"group": 5, "moa": "PSII inhibitors", "herbicides": ["metribuzin", "linuron", "terbuthylazine"], "resistance_risk": "medium"},
    {"group": 6, "moa": "PSII inhibitors (different binding)", "herbicides": ["bromoxynil"], "resistance_risk": "low"},
    {"group": 9, "moa": "EPSP synthase inhibitors", "herbicides": ["glyphosate"], "resistance_risk": "high"},
    {"group": 10, "moa": "Glutamine synthetase inhibitors", "herbicides": ["glufosinate"], "resistance_risk": "low"},
    {"group": 12, "moa": "Carotenoid biosynthesis (PDS)", "herbicides": ["diflufenican"], "resistance_risk": "low"},
    {"group": 13, "moa": "DOXP synthase inhibitors", "herbicides": ["clomazone"], "resistance_risk": "low"},
    {"group": 14, "moa": "PPO inhibitors", "herbicides": ["saflufenacil", "carfentrazone"], "resistance_risk": "low"},
    {"group": 15, "moa": "VLCFA inhibitors", "herbicides": ["metolachlor", "pyroxasulfone", "flufenacet"], "resistance_risk": "low"},
    {"group": 22, "moa": "PSI electron diverters", "herbicides": ["paraquat", "diquat"], "resistance_risk": "medium"},
    {"group": 27, "moa": "HPPD inhibitors", "herbicides": ["mesotrione", "tembotrione"], "resistance_risk": "low"}
  ]
}
```

### data/reference/known_resistance_chile.json
```json
{
  "confirmed_cases": [
    {
      "scientific_name": "Lolium multiflorum",
      "common_name": "Ballica",
      "hrac_groups": [1, 2],
      "first_year": 2007,
      "regions": ["Ñuble", "Biobío", "Araucanía"],
      "source": "weedscience.org"
    },
    {
      "scientific_name": "Lolium perenne",
      "common_name": "Ballica inglesa",
      "hrac_groups": [1, 2],
      "first_year": 2010,
      "regions": ["Biobío", "Araucanía"],
      "source": "weedscience.org"
    },
    {
      "scientific_name": "Avena fatua",
      "common_name": "Avenilla",
      "hrac_groups": [1, 2],
      "first_year": 2005,
      "regions": ["O'Higgins", "Maule", "Ñuble", "Biobío"],
      "source": "weedscience.org"
    },
    {
      "scientific_name": "Echinochloa crus-galli",
      "common_name": "Hualcacho",
      "hrac_groups": [2, 7],
      "first_year": 2012,
      "regions": ["Maule"],
      "source": "weedscience.org"
    },
    {
      "scientific_name": "Raphanus raphanistrum",
      "common_name": "Rábano silvestre",
      "hrac_groups": [2],
      "first_year": 2015,
      "regions": ["Araucanía"],
      "source": "weedscience.org"
    }
  ],
  "suspected_cases": [
    {
      "scientific_name": "Conyza bonariensis",
      "common_name": "Coniza",
      "hrac_groups": [9],
      "notes": "Confirmed in Argentina, suspected in Chile"
    },
    {
      "scientific_name": "Amaranthus hybridus",
      "common_name": "Bledo",
      "hrac_groups": [2, 5],
      "notes": "Confirmed in Brazil, monitor in Chile"
    }
  ]
}
```

---

## CLAUDE CODE INSTRUCTIONS

### Session 1: Phase 1 Execution

```
# In Cursor/Claude Code terminal:

1. Create project structure:
   mkdir -p agroia-weed-taxonomy/{data/{input,reference,queues,output},scripts,logs,docs}

2. Copy input files:
   - Place chilean_weeds_enriched_v2.json in data/input/
   - Create reference files from templates above

3. Run Phase 1:
   python scripts/phase1_consolidate.py

4. Review output:
   - Check data/output/phase1_report.md
   - Review queue assignments in data/queues/
```

### Session 2+: Phase 2 Enrichment

```
# For each enrichment session:

1. Select queue to process (start with Queue A)
2. Load 20-25 entries at a time
3. For each entry:
   - Search EPPO: "[scientific_name] site:gd.eppo.int"
   - Search resistance: "[scientific_name] site:weedscience.org"
   - Record findings
4. Update master database
5. Save progress
6. Log session in logs/phase2_sessions/
```

---

## SUCCESS CRITERIA

### Phase 1 Complete When:
- [ ] All 284 entries structured with genus/species extracted
- [ ] Family assigned to >90% of entries
- [ ] Weed type classified for all entries with family
- [ ] Four work queues generated
- [ ] Phase 1 report reviewed

### Phase 2 Complete When:
- [ ] All Queue A entries verified (EPPO + resistance)
- [ ] All Queue B entries enriched (biology + crops)
- [ ] All Queue C entries have basic data
- [ ] Queue D entries resolved or flagged
- [ ] Final database passes schema validation

---

## ESTIMATED TIMELINE

| Phase | Sessions | Entries/Session | Total Time |
|-------|----------|-----------------|------------|
| Phase 1 | 1 | 284 (automated) | 1 hour |
| Phase 2 - Queue A | 2-3 | 15-20 | 4-6 hours |
| Phase 2 - Queue B | 4-5 | 20-25 | 8-10 hours |
| Phase 2 - Queue C | 5-6 | 20-25 | 8-10 hours |
| Phase 2 - Queue D | 1-2 | varies | 2-4 hours |
| Validation | 1 | all | 2 hours |

**Total estimated: 25-35 hours over 2-3 weeks**
