"""
analisis_completo.py
────────────────────────────────────────────────────────────────────────
Analiza el archivo ejercicios_enriquecidos.json y produce un resumen
completo de:
  1. Grupos musculares (grupoMuscular) — con índice y cantidad
  2. Músculo objetivo detalle (musculoObjetivoDetalleEs) — todos los valores únicos
  3. Músculos secundarios (musculosSecundariosEs) — todos los valores únicos
  4. Tipos de ejercicio (tipo) — con índice y cantidad
  5. Partes del cuerpo (parteCuerpoEs) — valores únicos
  6. Equipamiento (equipamientoNombreEs) — valores únicos con cantidad
  7. Ejercicios sin lumbares (grupoMuscular == 11)
────────────────────────────────────────────────────────────────────────
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

# ── Mapa de índice grupoMuscular → nombre ─────────────────────────────
GRUPO_MUSCULAR = {
    0:  "pectorales",
    1:  "dorsales",
    2:  "biceps",
    3:  "triceps",
    4:  "hombros",
    5:  "piernas (cuádriceps)",
    6:  "abdominales",
    7:  "gluteos",
    8:  "antebrazos",
    9:  "trapecio",
    10: "pantorrillas",
    11: "lumbares",
    12: "isquiotibiales",
}

TIPO_EJERCICIO = {
    0: "peso / fuerza",
    1: "cardio",
    2: "resistencia",
    3: "estiramiento",
    4: "calistenia / peso corporal",
}

# ── Cargar JSON ────────────────────────────────────────────────────────
ruta = Path(__file__).parent / "data" / "ejercicios_enriquecidos.json"
print(f"📂 Cargando: {ruta}")
with open(ruta, encoding="utf-8") as f:
    ejercicios = json.load(f)

total = len(ejercicios)
print(f"✅ Cargados {total} ejercicios\n")

# ── 1. Grupos musculares ───────────────────────────────────────────────
grupos_cnt = Counter()
grupos_sin_mapeo = Counter()
for ej in ejercicios:
    idx = ej.get("grupoMuscular")
    if idx is None:
        grupos_sin_mapeo["SIN CAMPO"] += 1
    elif idx in GRUPO_MUSCULAR:
        grupos_cnt[idx] += 1
    else:
        grupos_sin_mapeo[f"idx={idx} (fuera de rango)"] += 1

# ── 2. Músculo objetivo detallado ─────────────────────────────────────
musculo_objetivo_cnt = Counter()
for ej in ejercicios:
    v = (ej.get("musculoObjetivoDetalleEs") or "SIN DATO").strip().lower()
    musculo_objetivo_cnt[v] += 1

# ── 3. Músculos secundarios ───────────────────────────────────────────
secundarios_cnt = Counter()
for ej in ejercicios:
    for m in (ej.get("musculosSecundariosEs") or []):
        secundarios_cnt[m.strip().lower()] += 1

# ── 4. Tipos de ejercicio ─────────────────────────────────────────────
tipo_cnt = Counter()
tipo_sin_mapeo = Counter()
for ej in ejercicios:
    idx = ej.get("tipo")
    if idx is None:
        tipo_sin_mapeo["SIN CAMPO"] += 1
    elif idx in TIPO_EJERCICIO:
        tipo_cnt[idx] += 1
    else:
        tipo_sin_mapeo[f"idx={idx} (fuera de rango)"] += 1

# ── 5. Partes del cuerpo ──────────────────────────────────────────────
parte_cuerpo_cnt = Counter()
for ej in ejercicios:
    v = (ej.get("parteCuerpoEs") or "SIN DATO").strip().lower()
    parte_cuerpo_cnt[v] += 1

# ── 6. Equipamiento ───────────────────────────────────────────────────
equipamiento_cnt = Counter()
for ej in ejercicios:
    v = (ej.get("equipamientoNombreEs") or "SIN DATO").strip().lower()
    equipamiento_cnt[v] += 1

# ── 7. Ejercicios bajo "lumbares" (idx 11) ────────────────────────────
lumbares = [ej for ej in ejercicios if ej.get("grupoMuscular") == 11]

# ── Detectar "lumbares" mencionados en musculoObjetivoDetalleEs ───────
lumbares_en_objetivo = [
    ej for ej in ejercicios
    if "lumbar" in (ej.get("musculoObjetivoDetalleEs") or "").lower()
    or "lower back" in (ej.get("musculoObjetivoDetalleEs") or "").lower()
    or "espalda baja" in (ej.get("musculoObjetivoDetalleEs") or "").lower()
]

# ── Detectar lumbares en músculos secundarios ─────────────────────────
lumbares_secundario = [
    ej for ej in ejercicios
    if any("lumbar" in m.lower() or "lower back" in m.lower()
           for m in (ej.get("musculosSecundariosEs") or []))
]

# ── Imprimir resultados ────────────────────────────────────────────────

SEPARADOR = "═" * 70

def titulo(texto):
    print(f"\n{SEPARADOR}")
    print(f"  {texto}")
    print(SEPARADOR)

titulo("1. DISTRIBUCIÓN POR GRUPO MUSCULAR (campo grupoMuscular)")
print(f"  {'IDX':<5} {'ENUM / NOMBRE':<30} {'CANTIDAD':>10}  {'% TOTAL':>8}")
print(f"  {'-'*4} {'-'*30} {'-'*10}  {'-'*8}")
for idx in sorted(GRUPO_MUSCULAR.keys()):
    cant = grupos_cnt.get(idx, 0)
    pct  = (cant / total * 100) if total else 0
    alerta = " ⚠️  NINGUNO" if cant == 0 else ""
    print(f"  {idx:<5} {GRUPO_MUSCULAR[idx]:<30} {cant:>10}  {pct:>7.1f}%{alerta}")
if grupos_sin_mapeo:
    print(f"\n  ⛔ Índices fuera del enum:")
    for k, v in grupos_sin_mapeo.items():
        print(f"     {k}: {v}")

titulo("2. MÚSCULO OBJETIVO DETALLADO (musculoObjetivoDetalleEs) — TOP 40")
print(f"  {'VALOR (EN ESPAÑOL)':<45} {'CANT.':>8}")
print(f"  {'-'*45} {'-'*8}")
for val, cnt in musculo_objetivo_cnt.most_common(40):
    print(f"  {val:<45} {cnt:>8}")
if len(musculo_objetivo_cnt) > 40:
    print(f"  ... y {len(musculo_objetivo_cnt) - 40} valores más")

titulo("3. MÚSCULOS SECUNDARIOS (musculosSecundariosEs) — TODOS LOS VALORES ÚNICOS")
print(f"  {'VALOR':<45} {'APARICIONES':>12}")
print(f"  {'-'*45} {'-'*12}")
for val, cnt in secundarios_cnt.most_common():
    print(f"  {val:<45} {cnt:>12}")

titulo("4. DISTRIBUCIÓN POR TIPO DE EJERCICIO (campo tipo)")
print(f"  {'IDX':<5} {'TIPO':<30} {'CANTIDAD':>10}  {'% TOTAL':>8}")
print(f"  {'-'*4} {'-'*30} {'-'*10}  {'-'*8}")
for idx in sorted(TIPO_EJERCICIO.keys()):
    cant = tipo_cnt.get(idx, 0)
    pct  = (cant / total * 100) if total else 0
    alerta = " ⚠️  NINGUNO" if cant == 0 else ""
    print(f"  {idx:<5} {TIPO_EJERCICIO[idx]:<30} {cant:>10}  {pct:>7.1f}%{alerta}")
if tipo_sin_mapeo:
    for k, v in tipo_sin_mapeo.items():
        print(f"  ⛔ {k}: {v}")

titulo("5. PARTES DEL CUERPO (parteCuerpoEs) — TODOS LOS VALORES")
print(f"  {'VALOR':<45} {'CANT.':>8}")
print(f"  {'-'*45} {'-'*8}")
for val, cnt in parte_cuerpo_cnt.most_common():
    print(f"  {val:<45} {cnt:>8}")

titulo("6. EQUIPAMIENTO (equipamientoNombreEs) — TODOS LOS VALORES")
print(f"  {'VALOR':<45} {'CANT.':>8}")
print(f"  {'-'*45} {'-'*8}")
for val, cnt in equipamiento_cnt.most_common():
    print(f"  {val:<45} {cnt:>8}")

titulo("7. EJERCICIOS CON grupoMuscular == 11 (lumbares)")
if lumbares:
    for ej in lumbares:
        print(f"  [{ej['id']}] {ej['nombre']}")
        print(f"     objetivo: {ej.get('musculoObjetivoDetalleEs')} | tipo: {ej.get('tipo')}")
else:
    print("  ⚠️  NINGÚN ejercicio tiene grupoMuscular = 11 (lumbares)")

titulo("7b. EJERCICIOS CON 'lumbar/lower back' EN musculoObjetivoDetalleEs")
print(f"  Total: {len(lumbares_en_objetivo)}")
for ej in lumbares_en_objetivo:
    print(f"  [{ej['id']}] {ej['nombre']}")
    print(f"     grupoMuscular: {ej.get('grupoMuscular')} | objetivo: {ej.get('musculoObjetivoDetalleEs')}")

titulo("7c. EJERCICIOS CON 'lumbar/lower back' EN musculosSecundariosEs")
print(f"  Total: {len(lumbares_secundario)}")
for ej in lumbares_secundario[:20]:
    secu = [m for m in (ej.get("musculosSecundariosEs") or [])
            if "lumbar" in m.lower() or "lower back" in m.lower()]
    print(f"  [{ej['id']}] {ej['nombre']}")
    print(f"     grupoMuscular: {ej.get('grupoMuscular')} | secundarios relevantes: {secu}")
if len(lumbares_secundario) > 20:
    print(f"  ... y {len(lumbares_secundario) - 20} más")

print(f"\n\n{'═'*70}")
print(f"  RESUMEN FINAL")
print(f"{'═'*70}")
print(f"  Total ejercicios en dataset:          {total}")
print(f"  Grupos musculares únicos (por índice): {len(grupos_cnt)}")
print(f"  Valores únicos en musculoObjetivo:    {len(musculo_objetivo_cnt)}")
print(f"  Valores únicos en musculoSecundario:  {len(secundarios_cnt)}")
print(f"  Tipos de ejercicio únicos:            {len(tipo_cnt)}")
print(f"  Partes del cuerpo únicas:             {len(parte_cuerpo_cnt)}")
print(f"  Tipos de equipamiento únicos:         {len(equipamiento_cnt)}")
print(f"  Lumbares (grupoMuscular=11):          {len(lumbares)}")
print(f"  Lumbares en objetivo:                 {len(lumbares_en_objetivo)}")
print(f"  Lumbares en secundarios:              {len(lumbares_secundario)}")
print(f"{'═'*70}\n")
