# AGROIA Weed Taxonomy Project

**Versión**: 3.0.0-phase2-complete
**Fecha**: 2026-01-13
**Estado**: Phase 2 Completado - Listo para integración

---

## Descripción del Proyecto

Este proyecto desarrolla una base de datos estructurada de **284 especies de malezas agrícolas chilenas** para integración con el sistema AgroIA. El objetivo es proporcionar información taxonómica, biológica y de manejo para asistir en la identificación y control de malezas en la agricultura chilena.

---

## Lo Que Hemos Desarrollado

### Phase 1: Consolidación de Datos

**Objetivo**: Estructurar y normalizar los datos crudos de malezas chilenas.

**Logros**:
- Procesamiento de 284 entradas de malezas desde fuente original (Kogan + AgroIA)
- Extracción automática de género y especie desde nombres científicos
- Asignación de familias botánicas a todas las entradas
- Clasificación por tipo de maleza (broadleaf, grass, sedge, aquatic, fern)
- Identificación de 33 entradas a nivel de género (spp.)
- Creación de sistema de queues por prioridad
- Generación de esquema JSON estandarizado (v3.0.0-phase1)

**Script**: `scripts/phase1_consolidate.py`

### Phase 2: Enriquecimiento de Datos

**Objetivo**: Agregar datos de fuentes externas (EPPO, WeedScience, CABI).

**Logros**:
- Enriquecimiento de 283/284 especies (99.6%)
- Códigos EPPO para todas las especies
- Ciclo de vida (annual/biennial/perennial)
- Hábito de crecimiento (erect/prostrate/rosette/tufted/climbing)
- Dificultad de control (easy/moderate/difficult/very_difficult)
- Distribución por regiones chilenas
- Estado de resistencia a herbicidas en Chile:
  - 7 casos confirmados (Lolium, Avena, Echinochloa, Raphanus)
  - 5 casos sospechados (Amaranthus, Conyza, Sorghum, Digitaria)
- Datos de resistencia global para especies de alta prioridad

**Script**: `scripts/phase2_enrich.py`

### Datos de Referencia Creados

- `data/reference/known_resistance_chile.json`: Casos documentados de resistencia en Chile
- `data/reference/family_assignments.json`: Asignaciones de familias por género
- `data/reference/hrac_groups.json`: Clasificación de grupos HRAC

---

## Estructura del Proyecto

```
agroia_weed_taxonomy_project/
├── data/
│   ├── input/                      # Datos originales (no modificar)
│   ├── output/                     # Datos procesados
│   │   ├── chilean_weeds_phase1.json   # ⭐ BASE DE DATOS PRINCIPAL
│   │   ├── phase1_report.md
│   │   └── phase2_report.md
│   ├── queues/                     # Archivos de priorización
│   │   ├── queue_A_high_priority.json
│   │   ├── queue_B_crop_weeds.json
│   │   ├── queue_C_standard.json
│   │   └── queue_D_verification.json
│   ├── reference/                  # Datos de referencia
│   │   ├── known_resistance_chile.json
│   │   ├── family_assignments.json
│   │   └── hrac_groups.json
│   └── backups/                    # Copias de seguridad automáticas
├── scripts/
│   ├── phase1_consolidate.py       # Script Phase 1
│   └── phase2_enrich.py            # Script Phase 2 (con todos los datos)
├── logs/                           # Logs de sesiones
└── README.md                       # Este documento
```

---

## Archivos para Transferir a AgroIA Dev

### Archivos Principales (REQUERIDOS)

| Archivo | Ubicación | Descripción |
|---------|-----------|-------------|
| **Base de datos** | `data/output/chilean_weeds_phase1.json` | Base de datos completa con 284 especies enriquecidas |
| **Resistencia Chile** | `data/reference/known_resistance_chile.json` | Casos documentados de resistencia a herbicidas |

### Archivos de Soporte (OPCIONALES)

| Archivo | Ubicación | Descripción |
|---------|-----------|-------------|
| Asignación familias | `data/reference/family_assignments.json` | Mapeo género → familia |
| Grupos HRAC | `data/reference/hrac_groups.json` | Clasificación de herbicidas |
| Scripts | `scripts/phase2_enrich.py` | Código con datos embebidos |

### Versión Recomendada

```
Versión de base de datos: 3.0.0-phase2-complete
Archivo: data/output/chilean_weeds_phase1.json
Tamaño: ~450 KB
Especies: 284
Enriquecidas: 283 (99.6%)
```

---

## Esquema de Datos (JSON)

### Estructura Principal

```json
{
  "_metadata": {
    "version": "3.0.0-phase2-complete",
    "total_weeds": 284,
    "phase2_status": "complete"
  },
  "weeds": [
    {
      "weed_id": "string",
      "common_name": "string",
      "scientific_name": "string",
      "eppo_code": "string (5 chars)",
      "family": "string",
      "genus": "string",
      "species": "string",
      "weed_type": "broadleaf|grass|sedge|aquatic|fern",
      "life_cycle": "annual|biennial|perennial",
      "growth_habit": "erect|prostrate|rosette|tufted|climbing",
      "control_difficulty": "easy|moderate|difficult|very_difficult",
      "chilean_regions": ["array of strings"],
      "resistance_chile": "object|string",
      "resistance_global": "object (optional)",
      "data_quality": "verified|partial|basic",
      "enrichment_status": "phase2_complete"
    }
  ]
}
```

### Campos Clave para AgroIA

| Campo | Uso en AgroIA |
|-------|---------------|
| `weed_id` | Identificador único para referencias |
| `common_name` | Mostrar al usuario |
| `scientific_name` | Búsqueda y validación |
| `eppo_code` | Integración con sistemas internacionales |
| `family` | Agrupación y filtros |
| `weed_type` | Filtro grass vs broadleaf |
| `life_cycle` | Recomendaciones de control |
| `control_difficulty` | Alertas y priorización |
| `chilean_regions` | Filtro geográfico |
| `resistance_chile` | Alertas de resistencia |

---

## Pendientes para Futuras Sesiones

### Alta Prioridad

- [ ] **Verificar especie faltante**: 1 de 284 no se enriqueció (verificar weed_id)
- [ ] **Validar con INIA**: Confirmar casos de resistencia sospechada
- [ ] **Agregar imágenes**: URLs de imágenes de referencia (iNaturalist, EPPO)

### Media Prioridad

- [ ] **Mejorar datos "basic"**: 230 especies con calidad básica → verificar con expertos
- [ ] **Completar campos opcionales**:
  - `seed_longevity_years`: Longevidad de semillas
  - `emergence_period`: Período de emergencia
  - `crops_affected`: Cultivos afectados
  - `preferred_soil`: Tipo de suelo preferido

### Baja Prioridad

- [ ] **Sinónimos completos**: Agregar todos los nombres alternativos
- [ ] **Especies de confusión**: Completar `confusion_species` para ID
- [ ] **Características distintivas**: Completar `distinguishing_features`

---

## Próximos Pasos para Integración

### 1. Transferencia a AgroIA Dev (Usuario)

```bash
# Copiar archivo principal
cp data/output/chilean_weeds_phase1.json /path/to/agroia-dev/data/

# Copiar referencia de resistencia
cp data/reference/known_resistance_chile.json /path/to/agroia-dev/data/
```

### 2. Validación Post-Transferencia

- [ ] Verificar que JSON se parsea correctamente
- [ ] Confirmar 284 entradas en array `weeds`
- [ ] Validar campos requeridos no nulos
- [ ] Probar búsqueda por nombre común y científico

### 3. Integración con UI AgroIA

- Implementar búsqueda de malezas
- Mostrar fichas de especies
- Filtros por región, tipo, familia
- Alertas de resistencia para especies confirmadas

### 4. Funcionalidades Futuras

- Integración con modelo de identificación por imagen
- Sistema de recomendación de herbicidas
- Mapa interactivo de distribución
- Alertas de resistencia emergente

---

## Comandos Útiles

### Ejecutar Scripts

```bash
# Phase 1: Consolidación (ya ejecutado)
python scripts/phase1_consolidate.py

# Phase 2: Enriquecimiento por queue
python scripts/phase2_enrich.py --apply-test-batch  # 5 especies
python scripts/phase2_enrich.py --apply-queue-a     # 36 especies alta prioridad
python scripts/phase2_enrich.py --apply-queue-b     # 12 especies crop weeds
python scripts/phase2_enrich.py --apply-queue-c     # 230 especies standard

# Modo dry-run (sin guardar)
python scripts/phase2_enrich.py --apply-queue-c --dry-run
```

### Verificar Base de Datos

```bash
# Contar especies
python3 -c "import json; d=json.load(open('data/output/chilean_weeds_phase1.json')); print(f'Total: {len(d[\"weeds\"])}')"

# Ver metadata
python3 -c "import json; d=json.load(open('data/output/chilean_weeds_phase1.json')); print(json.dumps(d['_metadata'], indent=2))"

# Buscar especie
python3 -c "import json; d=json.load(open('data/output/chilean_weeds_phase1.json')); print([w for w in d['weeds'] if 'ballica' in w['common_name'].lower()])"
```

---

## Estadísticas Finales

| Métrica | Valor |
|---------|-------|
| Total especies | 284 |
| Enriquecidas | 283 (99.6%) |
| Con código EPPO | 283 |
| Con ciclo de vida | 283 |
| Con regiones | 283 |
| Resistencia confirmada Chile | 7 |
| Resistencia sospechada Chile | 5 |
| Familias únicas | 42 |
| Géneros únicos | ~200 |

---

## Contacto y Contribuciones

**Proyecto**: AgroIA Weed Taxonomy
**Organización**: AgroIA / INIA Chile
**Última actualización**: 2026-01-13

---

*Documento generado para facilitar la transferencia e integración con AgroIA Dev*
