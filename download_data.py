import os
import shutil
import kagglehub

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CSV_TARGET = os.path.join(DATA_DIR, "pokemon.csv")
IMAGES_TARGET = os.path.join(DATA_DIR, "pokemon_images")


def find_file(root: str, filename_lower: str) -> str | None:
    for dirpath, _, files in os.walk(root):
        for f in files:
            if f.lower() == filename_lower:
                return os.path.join(dirpath, f)
    return None


def find_images_root(root: str) -> str | None:
    for dirpath, dirs, _ in os.walk(root):
        if dirs and all(os.path.isdir(os.path.join(dirpath, d)) for d in dirs[:3]):
            sample = os.path.join(dirpath, dirs[0])
            files = os.listdir(sample)
            if any(f.lower().endswith((".jpg", ".jpeg", ".png")) for f in files):
                return dirpath
    return root


def download_stats():
    print("[1/2] Descargando dataset de stats (abcsds/pokemon)...")
    path = kagglehub.dataset_download("abcsds/pokemon")
    print(f"      Descargado en: {path}")

    csv_src = find_file(path, "pokemon.csv")
    if not csv_src:
        print("      ERROR: no se encontró Pokemon.csv en el dataset descargado")
        return

    os.makedirs(DATA_DIR, exist_ok=True)
    shutil.copy2(csv_src, CSV_TARGET)
    print(f"      OK: copiado a {CSV_TARGET}")


def download_images():
    print("\n[2/2] Descargando dataset de imágenes (hlrhegemony/pokemon-image-dataset)...")
    path = kagglehub.dataset_download("hlrhegemony/pokemon-image-dataset")
    print(f"      Descargado en: {path}")

    images_root = find_images_root(path)
    if not images_root:
        print("      ERROR: no se encontró la carpeta de imágenes")
        return

    os.makedirs(IMAGES_TARGET, exist_ok=True)
    count = 0
    for item in os.listdir(images_root):
        src = os.path.join(images_root, item)
        if os.path.isdir(src):
            dst = os.path.join(IMAGES_TARGET, item)
            if not os.path.exists(dst):
                shutil.copytree(src, dst)
                count += 1

    print(f"      OK: {count} carpetas de Pokémon copiadas a {IMAGES_TARGET}")


if __name__ == "__main__":
    print("=" * 60)
    print("  Descarga de datasets de Kaggle para Bot - MonitorMach")
    print("=" * 60 + "\n")
    download_stats()
    download_images()
    print("\nListo. Ya puedes ejecutar 'python run_all.py' para arrancar los servicios.")
