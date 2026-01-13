# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AGROIA Weed Taxonomy Enrichment Project - A data enrichment pipeline for 284 Chilean agricultural weed species designed for the AgroIA decision support system. The project transforms a basic weed database into a comprehensive, multi-phase enriched database with taxonomic, biological, and agronomic data.

## Running the Project

```bash
# Run Phase 1 data consolidation (main entry point)
python3 scripts/phase1_consolidate.py
```

No external dependencies required - uses Python standard library only (json, re, datetime, pathlib).

## Architecture

### Data Pipeline Flow

```
data/input/chilean_weeds_enriched_v2.json (284 raw entries)
    ↓
scripts/phase1_consolidate.py
    ↓
data/output/chilean_weeds_phase1.json (structured entries)
data/output/phase1_report.md (statistics)
data/queues/queue_A_high_priority.json (42 resistance-prone species)
data/queues/queue_B_crop_weeds.json (12 important crop weeds)
data/queues/queue_C_standard.json (230 standard species)
data/queues/queue_D_verification.json (needs verification)
```

### Phase-Based Processing

- **Phase 1 (Complete)**: Taxonomy extraction, family mapping, weed type classification, priority queue assignment
- **Phase 2 (Planned)**: Web-based enrichment via EPPO, Weedscience.org, CABI ISC for resistance data and biological details

### Key Data Structures

Input entries contain: weed_id, common_name, scientific_name, alternative_names, taxonomic_synonyms, source

Output entries add: genus, species, family, weed_type (grass/sedge/broadleaf/aquatic/fern), enrichment_status, and placeholders for Phase 2 fields (eppo_code, life_cycle, resistance_documented, etc.)

### Priority Queue Logic

- **Queue A**: High-priority genera prone to herbicide resistance (Lolium, Avena, Echinochloa, Amaranthus, Conyza, etc.)
- **Queue B**: Important crop weeds and grasses
- **Queue C**: Standard species with verified taxonomy
- **Queue D**: Species needing taxonomic verification

## Key Files

- `scripts/phase1_consolidate.py` - Main processing script with taxonomy extraction, family mapping (450+ genera), and queue assignment
- `PROMPT_master.md` - Comprehensive project requirements and specifications
- `data/reference/hrac_groups.json` - Herbicide mode of action groups
- `data/reference/known_resistance_chile.json` - Confirmed/suspected resistance cases in Chile
- `data/reference/chilean_regions.json` - 16 Chilean regions with agricultural zones

## Domain Context

This is an agricultural domain project focused on:
- Chilean weed species identification and classification
- Herbicide resistance tracking (HRAC groups)
- Crop-weed associations
- Regional distribution across Chile's 16 administrative regions
