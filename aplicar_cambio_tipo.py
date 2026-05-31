# -*- coding: utf-8 -*-
import json
from pathlib import Path
import re

# Definir la ruta del dataset
ruta_json = Path(r"d:\Proyectos\Gym 2025\exercises-dataset\data\ejercicios_enriquecidos.json")

print(f"📂 Cargando dataset: {ruta_json}")
with open(ruta_json, encoding="utf-8") as f:
    ejercicios = json.load(f)

print(f"Total ejercicios cargados: {len(ejercicios)}")

# Palabras clave para Estiramiento / Movilidad
keywords_estiramiento = [
    r"\bestirar\b", r"\bestiramiento\b", r"\bestiramientos\b", r"\bflexibilidad\b", r"\bmovilidad\b", 
    r"\bstretch\b", r"\bstretching\b", r"\bstretches\b", r"\byoga\b", r"\bmovilizar\b", r"\belongar\b", r"\belongación\b"
]
regex_estiramiento = re.compile("|".join(keywords_estiramiento), re.IGNORECASE)

# Palabras clave para Resistencia (bandas, tensores, etc.)
keywords_resistencia = [
    r"\bbanda\b", r"\bbandas\b", r"\bband\b", r"\bbands\b", r"\bresistance band\b", r"\btensor\b", r"\btensores\b", r"\blastic\b", r"\belastico\b"
]
regex_resistencia = re.compile("|".join(keywords_resistencia), re.IGNORECASE)

cambiados_estiramiento = 0
cambiados_resistencia = 0
no_cambiados = 0

for ej in ejercicios:
    # Solo evaluamos los que son tipo = 4 (Calistenia)
    if ej.get("tipo") == 4:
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
            
        # Evaluar si califica como resistencia
        es_resistencia = False
        if "banda" in equip or "band" in equip:
            es_resistencia = True
        elif regex_resistencia.search(nombre_es) or regex_resistencia.search(nombre_en):
            es_resistencia = True
            
        if es_estiramiento:
            ej["tipo"] = 3
            cambiados_estiramiento += 1
        elif es_resistencia:
            ej["tipo"] = 2
            cambiados_resistencia += 1
        else:
            no_cambiados += 1

print("\n⚙️ Proceso de actualización:")
print(f"--------------------------------")
print(f"Actualizados a ESTIRAMIENTO (tipo=3): {cambiados_estiramiento}")
print(f"Actualizados a RESISTENCIA  (tipo=2): {cambiados_resistencia}")
print(f"Permanecen como CALISTENIA (tipo=4):   {no_cambiados}")

# Guardar los cambios de vuelta al archivo JSON
print(f"\n💾 Guardando cambios en: {ruta_json}")
with open(ruta_json, "w", encoding="utf-8") as f:
    json.dump(ejercicios, f, ensure_ascii=False, indent=2)

print("✅ Archivo JSON actualizado y guardado correctamente.")
