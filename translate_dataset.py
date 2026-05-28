import json
import os
import urllib.request
import urllib.parse
import time
import random

# Rutas de los archivos
INPUT_FILE = r"d:\Proyectos\Gym 2025\exercises-dataset\data\exercises.json"
OUTPUT_FILE = r"d:\Proyectos\Gym 2025\exercises-dataset\data\exercises_translated.json"

# Endpoint gratuito de Google Translate
def google_translate(text, target_lang='es', source_lang='en'):
    if not text or not text.strip():
        return text
    
    # Limpieza básica
    text = text.strip()
    
    # URL de Google Translate sin API key
    url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl={source_lang}&tl={target_lang}&dt=t&q={urllib.parse.quote(text)}"
    
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    )
    
    max_retries = 5
    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                translated_chunks = []
                for chunk in data[0]:
                    if chunk[0]:
                        translated_chunks.append(chunk[0])
                return "".join(translated_chunks)
        except Exception as e:
            wait_time = (attempt + 1) * 2 + random.uniform(0.5, 1.5)
            print(f"\n⚠️ Error al traducir '{text[:30]}...' (Intento {attempt + 1}/{max_retries}): {e}")
            print(f"Esperando {wait_time:.2f} segundos antes de reintentar...")
            time.sleep(wait_time)
            
    return None

def load_dataset(filepath):
    if not os.path.exists(filepath):
        print(f"❌ Error: El archivo {filepath} no existe.")
        return None
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_dataset(data, filepath):
    # Escribir a un archivo temporal primero y luego renombrar para evitar corrupción
    temp_filepath = filepath + ".tmp"
    with open(temp_filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    if os.path.exists(filepath):
        os.remove(filepath)
    os.rename(temp_filepath, filepath)

def main():
    print("🚀 Iniciando script de traducción automática del Dataset al Español...")
    
    # Cargar datos
    if os.path.exists(OUTPUT_FILE):
        print(f"📝 Se detectó un progreso guardado anterior en {OUTPUT_FILE}. Cargando progreso...")
        exercises = load_dataset(OUTPUT_FILE)
    else:
        print(f"📂 Cargando dataset original desde {INPUT_FILE}...")
        exercises = load_dataset(INPUT_FILE)
        
    if not exercises:
        print("❌ No se pudieron cargar los ejercicios. Abortando.")
        return

    total = len(exercises)
    print(f"📊 Total de ejercicios a procesar: {total}")
    
    # Diccionarios de caché para evitar peticiones duplicadas a la API
    cache = {
        "names": {},
        "categories": {},
        "equipments": {},
        "targets": {},
        "steps": {},
        "muscles": {}
    }
    
    # Poblar la caché inicial con lo que ya está traducido en el archivo de salida
    for ex in exercises:
        # Categorías, equipamiento y objetivos
        if "category_es" in ex and ex["category"] and ex["category_es"]:
            cache["categories"][ex["category"]] = ex["category_es"]
        if "equipment_es" in ex and ex["equipment"] and ex["equipment_es"]:
            cache["equipments"][ex["equipment"]] = ex["equipment_es"]
        if "target_es" in ex and ex["target"] and ex["target_es"]:
            cache["targets"][ex["target"]] = ex["target_es"]
        
        # Nombre
        if "name_es" in ex and ex["name"] and ex["name_es"]:
            cache["names"][ex["name"]] = ex["name_es"]
            
        # Pasos individuales
        if "instruction_steps" in ex and "es" in ex["instruction_steps"] and "en" in ex["instruction_steps"]:
            steps_en = ex["instruction_steps"]["en"]
            steps_es = ex["instruction_steps"]["es"]
            if steps_en and steps_es and len(steps_en) == len(steps_es):
                for en_step, es_step in zip(steps_en, steps_es):
                    cache["steps"][en_step] = es_step

    print(f"🧠 Caché inicial cargada con {len(cache['steps'])} pasos e instrucciones ya traducidas.")

    translated_count = 0
    skipped_count = 0
    
    for i, ex in enumerate(exercises):
        # Un ejercicio se considera completado si ya tiene name_es y las instrucciones en español
        has_name_es = "name_es" in ex and ex["name_es"]
        has_instructions_es = ("instructions" in ex and "es" in ex["instructions"] and ex["instructions"]["es"])
        has_steps_es = ("instruction_steps" in ex and "es" in ex["instruction_steps"] and ex["instruction_steps"]["es"])
        
        if has_name_es and has_instructions_es and has_steps_es:
            skipped_count += 1
            continue

        print(f"\n🔄 [{i+1}/{total}] Traduciendo ejercicio ID: {ex['id']} - '{ex['name']}'")
        
        # 1. Traducir Nombre (Name)
        name_en = ex["name"]
        if name_en in cache["names"]:
            ex["name_es"] = cache["names"][name_en]
        else:
            trans = google_translate(name_en)
            if trans:
                ex["name_es"] = trans.title()  # Formato Capitalizado
                cache["names"][name_en] = ex["name_es"]
                time.sleep(random.uniform(0.1, 0.3))  # Pequeña pausa
            else:
                ex["name_es"] = name_en  # Fallback

        # 2. Traducir Categoría (Category / Body Part)
        category_en = ex.get("category", "")
        if category_en:
            if category_en in cache["categories"]:
                ex["category_es"] = cache["categories"][category_en]
                ex["body_part_es"] = cache["categories"][category_en]
            else:
                trans = google_translate(category_en)
                if trans:
                    ex["category_es"] = trans.lower()
                    ex["body_part_es"] = trans.lower()
                    cache["categories"][category_en] = ex["category_es"]
                    time.sleep(random.uniform(0.1, 0.2))
                else:
                    ex["category_es"] = category_en
                    ex["body_part_es"] = category_en

        # 3. Traducir Equipamiento (Equipment)
        equipment_en = ex.get("equipment", "")
        if equipment_en:
            if equipment_en in cache["equipments"]:
                ex["equipment_es"] = cache["equipments"][equipment_en]
            else:
                trans = google_translate(equipment_en)
                if trans:
                    ex["equipment_es"] = trans.lower()
                    cache["equipments"][equipment_en] = ex["equipment_es"]
                    time.sleep(random.uniform(0.1, 0.2))
                else:
                    ex["equipment_es"] = equipment_en

        # 4. Traducir Objetivo (Target)
        target_en = ex.get("target", "")
        if target_en:
            if target_en in cache["targets"]:
                ex["target_es"] = cache["targets"][target_en]
            else:
                trans = google_translate(target_en)
                if trans:
                    ex["target_es"] = trans.lower()
                    cache["targets"][target_en] = ex["target_es"]
                    time.sleep(random.uniform(0.1, 0.2))
                else:
                    ex["target_es"] = target_en

        # 5. Traducir Pasos (Instruction Steps)
        if "instruction_steps" in ex and "en" in ex["instruction_steps"]:
            steps_en = ex["instruction_steps"]["en"]
            steps_es = []
            
            for step in steps_en:
                if step in cache["steps"]:
                    steps_es.append(cache["steps"][step])
                else:
                    trans = google_translate(step)
                    if trans:
                        steps_es.append(trans)
                        cache["steps"][step] = trans
                        time.sleep(random.uniform(0.2, 0.5))  # Mayor pausa para las instrucciones largas
                    else:
                        steps_es.append(step)  # Fallback
            
            ex["instruction_steps"]["es"] = steps_es
            
            # Construir la instrucción unificada uniendo los pasos con un espacio
            if "instructions" not in ex:
                ex["instructions"] = {}
            ex["instructions"]["es"] = " ".join(steps_es)
            
        elif "instructions" in ex and "en" in ex["instructions"]:
            # Fallback en caso de que no tenga instruction_steps pero sí instructions
            instr_en = ex["instructions"]["en"]
            trans = google_translate(instr_en)
            if trans:
                ex["instructions"]["es"] = trans
                time.sleep(random.uniform(0.3, 0.6))
            else:
                ex["instructions"]["es"] = instr_en

        translated_count += 1
        
        # Guardar progreso periódicamente cada 10 ejercicios para evitar pérdida por interrupciones
        if translated_count % 10 == 0:
            print(f"\n💾 Guardando progreso parcial en {OUTPUT_FILE}... ({i+1}/{total} procesados)")
            save_dataset(exercises, OUTPUT_FILE)
            print("✅ Guardado exitoso. Continuando...\n")

    # Guardado final de seguridad
    print(f"\n🎉 ¡Proceso finalizado! Guardando base de datos final en {OUTPUT_FILE}...")
    save_dataset(exercises, OUTPUT_FILE)
    
    print(f"📊 Estadísticas finales:")
    print(f"  - Ejercicios ya traducidos previamente saltados: {skipped_count}")
    print(f"  - Ejercicios traducidos en esta sesión: {translated_count}")
    print(f"  - Total procesados en el archivo final: {total}")
    print(f"🚀 ¡Todo listo! El archivo traducido se guardó correctamente.")

if __name__ == "__main__":
    main()
