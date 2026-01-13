# AGROIA Weed Taxonomy - Phase 1 Report
**Generated**: 2026-01-13 12:27

---

## Executive Summary

Phase 1 consolidation processed **284 weed entries** from the Chilean agricultural weed database. Data has been structured, classified by family and weed type, and organized into priority queues for Phase 2 enrichment.

---

## Statistics

### Overall
| Metric | Count |
|--------|------:|
| Total entries | 284 |
| Entries with family assigned | 284 |
| Unique families | 42 |
| Weed types classified | 284 |
| With alternative names | 79 |
| With taxonomic synonyms | 32 |
| Genus-level only (spp.) | 33 |

### Work Queues
| Queue | Priority | Entries | Description |
|:-----:|:---------|--------:|:------------|
| **A** | HIGH | 42 | Resistance-prone genera |
| **B** | MEDIUM | 12 | Crop weeds & grasses |
| **C** | STANDARD | 230 | Standard processing |
| **D** | VERIFY | 0 | Needs identification |

---

## Family Distribution (Top 15)

| Family | Count | Type |
|--------|------:|:-----|
| Poaceae | 49 | grass |
| Asteraceae | 46 | broadleaf |
| Fabaceae | 19 | broadleaf |
| Brassicaceae | 14 | broadleaf |
| Caryophyllaceae | 11 | broadleaf |
| Euphorbiaceae | 10 | broadleaf |
| Amaranthaceae | 9 | broadleaf |
| Polygonaceae | 9 | broadleaf |
| Rosaceae | 8 | broadleaf |
| Plantaginaceae | 8 | broadleaf |
| Malvaceae | 7 | broadleaf |
| Papaveraceae | 7 | broadleaf |
| Solanaceae | 7 | broadleaf |
| Apiaceae | 6 | broadleaf |
| Boraginaceae | 6 | broadleaf |

---

## Weed Type Distribution

| Type | Count | Percentage |
|------|------:|-----------:|
| broadleaf | 217 | 76.4% |
| grass | 49 | 17.3% |
| sedge | 11 | 3.9% |
| aquatic | 5 | 1.8% |
| fern | 2 | 0.7% |

---

## Queue A: High Priority Species (First 20)

These genera have documented resistance globally and should be prioritized for resistance status verification.

| Scientific Name | Common Name | Family |
|-----------------|-------------|--------|
| Amaranthus deflexus | Bledo | Amaranthaceae |
| Amaranthus hybridus | Bledo | Amaranthaceae |
| Amaranthus retroflexus | Bledo | Amaranthaceae |
| Amaranthus viridis | Bledo | Amaranthaceae |
| Avena fatua | Avenilla | Poaceae |
| Lolium spp. | Ballica | Poaceae |
| Lolium multiflorum | Ballica anual | Poaceae |
| Lolium perenne | Ballica inglesa | Poaceae |
| Lolium rigidum | Ballica wimera | Poaceae |
| Amaranthus spp. | Bledo | Amaranthaceae |
| Bromus spp. | Bromo | Poaceae |
| Chenopodium ambrosioides | Paico | Amaranthaceae |
| Chenopodium multifidum | Paico | Amaranthaceae |
| Cynodon dactylon | Chépica | Poaceae |
| Paspalum dilatatum | Chépica gigante | Poaceae |
| Lolium temulentum | Cizaña | Poaceae |
| Conyza bonariensis | Coniza | Asteraceae |
| Conyza canadensis | Coniza | Asteraceae |
| Conyza floribunda | Coniza | Asteraceae |
| Eleusine indica | Pasto alambre | Poaceae |

*...and 22 more entries*

---

## Queue D: Verification Needed (All 0 entries)

These entries need taxonomic verification before enrichment.

| Weed ID | Common Name | Current Scientific Name |
|---------|-------------|------------------------|

---

## Genus-Only Entries (Taxonomic Verification Recommended)

These 33 entries have only genus-level identification (spp.) and may need species-level verification in Phase 2.

| Weed ID | Common Name | Scientific Name | Family |
|---------|-------------|-----------------|--------|
| chepica_del_sur | Chépica del sur | Agrostis sp. | Poaceae |
| hualtata | Hualtata | Alisma spp. | Alismataceae |
| bledo | Bledo | Amaranthus spp. | Amaranthaceae |
| argemone_spp | Cardo blanco | Argemone spp. | Papaveraceae |
| romerillo | Romerillo | Baccharis spp. | Asteraceae |
| bromo | Bromo | Bromus spp. | Poaceae |
| cardo | Cardo | Carduus spp. | Asteraceae |
| cerastio | Cerastio | Cerastium spp. | Caryophyllaceae |
| cuscuta_spp | Cúscuta | Cuscuta spp. | Convolvulaceae |
| hualcacho | Hualcacho | Echinochloa spp. | Poaceae |
| pasto_alambre | Pasto alambre | Eleusine spp. | Poaceae |
| alfilerillo | Alfilerillo | Erodium spp. | Geraniaceae |
| pichoga | Pichoga | Euphorbia spp. | Euphorbiaceae |
| festuca_spp | Festuca | Festuca spp. | Poaceae |
| hierba_de_la_culebra | Hierba de la culebra | Fumaria spp. | Papaveraceae |
| cebada_voluntaria | Cebada voluntaria | Hordeum spp. | Poaceae |
| junquillo | Junquillo | Juncus sp. | Juncaceae |
| ballica | Ballica | Lolium spp. | Poaceae |
| malva | Malva | Malva spp. | Malvaceae |
| manzanilla | Manzanilla | Matricaria spp. | Asteraceae |

*...and 13 more entries (see `_genus_only_entries` in JSON)*

---

## Validation Summary

✓ All entries passed validation checks.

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
