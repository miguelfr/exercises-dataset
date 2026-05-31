# -*- coding: utf-8 -*-
import json
from pathlib import Path
import re

# Definir la ruta del dataset
ruta_json = Path(r"d:\Proyectos\Gym 2025\exercises-dataset\data\ejercicios_enriquecidos.json")

print(f"Leyendo dataset en: {ruta_json}")
with open(ruta_json, encoding="utf-8") as f:
    ejercicios = json.load(f)

print(f"Total ejercicios cargados: {len(ejercicios)}")

# Filtrar por tipo == 4 (Calistenia)
calistenia_list = [e for e in ejercicios if e.get("tipo") == 4]
print(f"Total ejercicios clasificados como Calistenia (tipo=4): {len(calistenia_list)}")

# Palabras clave para Estiramiento / Movilidad en español o inglés
keywords_estiramiento = [
    r"\bestirar\b", r"\bestiramiento\b", r"\bestiramientos\b", r"\bflexibilidad\b", r"\bmovilidad\b", 
    r"\bstretch\b", r"\bstretching\b", r"\bstretches\b", r"\byoga\b", r"\bmovilizar\b", r"\belongar\b", r"\belongación\b"
]
regex_estiramiento = re.compile("|".join(keywords_estiramiento), re.IGNORECASE)

# Palabras clave para Resistencia (bandas, tensores, etc.) en Calistenia
# Nota: Si el equipamiento es "banda" o "banda de resistencia", o si se menciona en el nombre/descripción.
keywords_resistencia = [
    r"\bbanda\b", r"\bbandas\b", r"\bband\b", r"\bbands\b", r"\bresistance band\b", r"\btensor\b", r"\btensores\b", r"\blastic\b", r"\belastico\b"
]
regex_resistencia = re.compile("|".join(keywords_resistencia), re.IGNORECASE)

estiramiento_candidatos = []
resistencia_candidatos = []
calistenia_pura = []

for ej in calistenia_list:
    nombre_es = ej.get("nombre") or ""
    nombre_en = ej.get("nombreEn") or ""
    desc = ej.get("descripcion") or ""
    equip = (ej.get("equipamientoNombreEs") or "").lower()
    
    # Evaluar si califica como estiramiento
    es_estiramiento = False
    if regex_estiramiento.search(nombre_es) or regex_estiramiento.search(nombre_en) or regex_estiramiento.search(desc):
        es_estiramiento = True
    elif "estiramiento" in (ej.get("musculoObjetivoDetalleEs") or "").lower():
        es_estiramiento = True
        
    # Evaluar si califica como resistencia (bandas)
    es_resistencia = False
    if "banda" in equip or "band" in equip:
        es_resistencia = True
    elif regex_resistencia.search(nombre_es) or regex_resistencia.search(nombre_en):
        es_resistencia = True
        
    # Clasificación mutua excluyente (priorizando estiramiento si hay cruce, por seguridad)
    if es_estiramiento:
        estiramiento_candidatos.append(ej)
    elif es_resistencia:
        resistencia_candidatos.append(ej)
    else:
        calistenia_pura.append(ej)

print(f"\nResultados del Relevamiento:")
print(f"--------------------------------")
print(f"Candidatos a Estiramiento: {len(estiramiento_candidatos)}")
print(f"Candidatos a Resistencia:  {len(resistencia_candidatos)}")
print(f"Calistenia Pura restante:  {len(calistenia_pura)}")

# Guardar un informe detallado con ejemplos
informe_ruta = Path(r"d:\Proyectos\Gym 2025\exercises-dataset\relevamiento_calistenia.txt")
with open(informe_ruta, "w", encoding="utf-8") as out:
    out.write("INFORME DE RELEVAMIENTO DE EJERCICIOS DE CALISTENIA\n")
    out.write("==================================================\n\n")
    out.write(f"Total Ejercicios en Calistenia (tipo=4): {len(calistenia_list)}\n")
    out.write(f"-> Propuestos para ESTIRAMIENTO: {len(estiramiento_candidatos)} ({(len(estiramiento_candidatos)/len(calistenia_list)*100):.1f}%)\n")
    out.write(f"-> Propuestos para RESISTENCIA:  {len(resistencia_candidatos)} ({(len(resistencia_candidatos)/len(calistenia_list)*100):.1f}%)\n")
    out.write(f"-> Permanecen en Calistenia Pura: {len(calistenia_pura)} ({(len(calistenia_pura)/len(calistenia_list)*100):.1f}%)\n\n")
    
    out.write("--- EJEMPLOS DETALLADOS DE PROPUESTAS DE ESTIRAMIENTO ---\n")
    for i, ej in enumerate(estiramiento_candidatos[:10], 1):
        out.write(f"\n{i}. ID: {ej.get('id')} | Nombre: {ej.get('nombre')}\n")
        out.write(f"   Nombre EN: {ej.get('nombreEn')}\n")
        out.write(f"   Equipamiento: {ej.get('equipamientoNombreEs')}\n")
        out.write(f"   Músculo Objetivo: {ej.get('musculoObjetivoDetalleEs')}\n")
        out.write(f"   Descripción: {ej.get('descripcion')[:250]}...\n")
        
    out.write("\n\n--- EJEMPLOS DETALLADOS DE PROPUESTAS DE RESISTENCIA ---\n")
    for i, ej in enumerate(resistencia_candidatos[:10], 1):
        out.write(f"\n{i}. ID: {ej.get('id')} | Nombre: {ej.get('nombre')}\n")
        out.write(f"   Nombre EN: {ej.get('nombreEn')}\n")
        out.write(f"   Equipamiento: {ej.get('equipamientoNombreEs')}\n")
        out.write(f"   Músculo Objetivo: {ej.get('musculoObjetivoDetalleEs')}\n")
        out.write(f"   Descripción: {ej.get('descripcion')[:250]}...\n")

print(f"\nInforme guardado en: {informe_ruta}")
