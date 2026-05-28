import json
import os
import re
import unicodedata

def generar_id_slug(nombre_en, id_original):
    # Convertir a minúsculas
    slug = nombre_en.lower()
    # Reemplazar caracteres no alfanuméricos por espacios
    slug = re.sub(r'[^a-z0-9\s]', ' ', slug)
    # Reemplazar múltiples espacios por un guion bajo
    slug = re.sub(r'\s+', '_', slug.strip())
    # Si queda vacío, usar fallback
    if not slug:
        slug = f"exercise_{id_original}"
    return f"ex_{slug}"

# Rutas de los archivos
INPUT_FILE = r"d:\Proyectos\Gym 2025\exercises-dataset\data\exercises_translated.json"
OUTPUT_FILE = r"d:\Proyectos\Gym 2025\exercises-dataset\data\ejercicios_enriquecidos.json"

# Nombre de usuario y repositorio de GitHub consensuados
GITHUB_USER = "miguelfr"
GITHUB_REPO = "exercises-dataset"
GITHUB_CDN_BASE = f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/main/"

# Diccionarios de mapeo para enums de gym_core
MAPEO_MUSCULOS = {
    "abdominales": 6, "abs": 6, "oblicuos": 6, "obliques": 6, "hip flexors": 6, "flexores de cadera": 6,
    "pectorales": 0, "pecho": 0, "chest": 0,
    "dorsales": 1, "espalda": 1, "lats": 1, "espalda media": 1, "middle back": 1,
    "bíceps": 2, "biceps": 2,
    "tríceps": 3, "triceps": 3,
    "hombros": 4, "deltoides": 4, "shoulders": 4,
    "piernas": 5, "cuádriceps": 5, "quads": 5, "quadriceps": 5, "adductores": 5, "abductores": 5, "adductors": 5, "abductors": 5,
    "glúteos": 7, "gluteos": 7, "glutes": 7,
    "antebrazos": 8, "forearms": 8,
    "trapecio": 9, "traps": 9,
    "pantorrillas": 10, "calves": 10, "pantorrilla": 10,
    "lumbares": 11, "lower back": 11, "espalda baja": 11,
    "isquiotibiales": 12, "hamstrings": 12
}

MAPEO_CATEGORIAS = {
    "peso": 0, "fuerza": 0, "strength": 0, "barra": 0, "mancuerna": 0, "cable": 0, "leverage machine": 0,
    "cardio": 1,
    "resistencia": 2, "plyometrics": 2, "powerlifting": 2,
    "estiramiento": 3, "stretching": 3, "flexibility": 3,
    "calistenia": 4, "peso corporal": 4, "bodyweight": 4, "body weight": 4
}

def normalizar_texto(texto):
    if not texto:
        return ""
    texto = texto.strip().lower()
    # Eliminar acentos y diacríticos de forma limpia
    return "".join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )

def obtener_grupo_muscular_index(ex):
    # Probar target_es, target, muscle_group
    valores = [
        ex.get("target_es", ""),
        ex.get("target", ""),
        ex.get("muscle_group", "")
    ]
    
    for val in valores:
        norm = normalizar_texto(val)
        if norm in MAPEO_MUSCULOS:
            return MAPEO_MUSCULOS[norm]
            
    # Intentar coincidencia parcial
    for val in valores:
        norm = normalizar_texto(val)
        for clave, index in MAPEO_MUSCULOS.items():
            if clave in norm or norm in clave:
                return index
                
    # Fallback por defecto: 6 (Abdominales)
    return 6

def obtener_tipo_ejercicio_index(ex):
    # Probar category_es, category, equipment, body_part
    valores = [
        ex.get("category_es", ""),
        ex.get("category", ""),
        ex.get("equipment", "")
    ]
    
    for val in valores:
        norm = normalizar_texto(val)
        if norm in MAPEO_CATEGORIAS:
            return MAPEO_CATEGORIAS[norm]
            
    # Intentar coincidencia parcial
    for val in valores:
        norm = normalizar_texto(val)
        for clave, index in MAPEO_CATEGORIAS.items():
            if clave in norm or norm in clave:
                return index
                
    # Fallback por defecto: 4 (Calistenia/Peso Corporal)
    return 4

def main():
    print(">>> Iniciando Consolidacion y Enriquecimiento del Dataset...")
    
    if not os.path.exists(INPUT_FILE):
        print(f"ERROR: El archivo traducido no se encuentra en {INPUT_FILE}")
        return
        
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        exercises = json.load(f)
        
    total = len(exercises)
    print(f"Dataset cargado correctamente. Procesando {total} ejercicios...")
    
    ejercicios_enriquecidos = []
    ids_ocupados = set()
    
    for i, ex in enumerate(exercises):
        # 1. Resolver el nombre en español (name_es) y original (name)
        nombre_es = ex.get("name_es", ex.get("name", "Ejercicio sin nombre")).strip()
        nombre_en = ex.get("name", "").strip()
        
        # 2. Mapear enums a partir del diccionario anatomico
        grupo_muscular_idx = obtener_grupo_muscular_index(ex)
        tipo_ejercicio_idx = obtener_tipo_ejercicio_index(ex)
        
        # 3. Consolidar explicaciones y pasos instruccionales en español
        pasos_es = []
        if "instruction_steps" in ex and "es" in ex["instruction_steps"]:
            pasos_es = ex["instruction_steps"]["es"]
            
        descripcion_es = ex.get("instructions", {}).get("es", "")
        if not descripcion_es:
            if pasos_es:
                descripcion_es = " ".join(pasos_es)
            else:
                descripcion_es = "Sin instrucciones detalladas."
                
        # 4. Formatear la URL de la animacion usando tu repositorio publico de GitHub
        rel_gif_url = ex.get("gif_url", "")
        if rel_gif_url:
            # Asegurar que no tenga barras duplicadas y use la estructura del raw de GitHub
            nombre_archivo = rel_gif_url.replace("videos/", "")
            imagen_url_completa = f"{GITHUB_CDN_BASE}videos/{nombre_archivo}"
        else:
            imagen_url_completa = ""
            
        # Generar el ID semántico basado en el estándar oficial de GymSaaS: ex_[slug]
        id_slug = generar_id_slug(nombre_en, ex.get("id", ""))
        if id_slug in ids_ocupados:
            id_slug = f"{id_slug}_{ex.get('id', '')}"
        ids_ocupados.add(id_slug)

        # 5. Estructurar el objeto de salida enriquecido compatible con gym_core extendido
        ejercicio_formateado = {
            "id": id_slug,
            "nombre": nombre_es,
            "nombreEn": nombre_en,
            "grupoMuscular": grupo_muscular_idx,
            "tipo": tipo_ejercicio_idx,
            "descripcion": descripcion_es,
            "pasosInstruccionEs": pasos_es,
            "imagenUrl": imagen_url_completa,
            "parteCuerpoEs": ex.get("body_part_es", ex.get("body_part", "")),
            "musculoObjetivoDetalleEs": ex.get("target_es", ex.get("target", "")),
            "musculosSecundariosEs": ex.get("secondary_muscles", []),
            "equipamientoNombreEs": ex.get("equipment_es", ex.get("equipment", "")),
            "equipamientoBaseId": None  # Vinculado dinamicamente en tiempo de ejecucion de la App
        }
        
        ejercicios_enriquecidos.append(ejercicio_formateado)
        
    print(f"Guardando {len(ejercicios_enriquecidos)} registros consolidados en {OUTPUT_FILE}...")
    
    # Crear directorio si no existe
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(ejercicios_enriquecidos, f, ensure_ascii=False, indent=2)
        
    print(">>> Consolidacion y Enriquecimiento finalizados con exito!")
    print(f"Archivo de salida listo en: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
