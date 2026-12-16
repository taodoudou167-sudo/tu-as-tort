"""Construit le site dans _site/ : pages + modèle d'IA téléchargé depuis Hugging Face.

Lancé par GitHub Actions (voir .github/workflows/publier.yml). Le modèle n'est jamais
stocké dans le dépôt : il est récupéré à chaque publication (avec cache) et servi par
GitHub Pages, pour que le navigateur n'ait besoin d'aucun autre site.
"""
import json
import shutil
import sys
import urllib.request
from pathlib import Path

MODEL_ID = "Qwen2.5-1.5B-Instruct-q4f16_1-MLC"
HF_REPO = "mlc-ai/" + MODEL_ID
# Bibliothèque WebGPU du modèle, celle prévue par web-llm 0.2.79 (modelVersion v0_2_48).
# Ne pas passer à web-llm 0.2.89 : testé le 16.12.2026, ses réponses sont incohérentes sur GPU NVIDIA.
WASM_URL = ("https://raw.githubusercontent.com/mlc-ai/binary-mlc-llm-libs/main/"
            "web-llm-models/v0_2_48/Qwen2-1.5B-Instruct-q4f16_1-ctx4k_cs1k-webgpu.wasm")
SITE_FILES = ["index.html", "worker.js", "web-llm-0.2.79.js", "archivo.woff2",
              "icon-180.png", "icon-512.png", "manifest.webmanifest"]
PAGES_LIMIT = 1_000_000_000  # GitHub Pages : 1 Go maximum par site

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "hf-cache" / MODEL_ID
SITE = ROOT / "_site"


def shards_ok(folder: Path) -> bool:
    """Vrai si ndarray-cache.json est là et que chaque fragment a exactement la bonne taille."""
    manifest = folder / "ndarray-cache.json"
    if not manifest.is_file():
        return False
    records = json.loads(manifest.read_text())["records"]
    for rec in records:
        shard = folder / rec["dataPath"]
        if not shard.is_file() or shard.stat().st_size != rec["nbytes"]:
            print(f"Fragment manquant ou incomplet : {rec['dataPath']}")
            return False
    return True


def ensure_ndarray_manifest() -> None:
    """web-llm 0.2.79 lit ndarray-cache.json ; certains dépôts n'ont plus que tensor-cache.json."""
    if not (CACHE / "ndarray-cache.json").is_file() and (CACHE / "tensor-cache.json").is_file():
        shutil.copy2(CACHE / "tensor-cache.json", CACHE / "ndarray-cache.json")


def download_model() -> None:
    ensure_ndarray_manifest()
    if shards_ok(CACHE) and (CACHE / "mlc-chat-config.json").is_file():
        print("Modèle déjà en cache.")
        return
    from huggingface_hub import snapshot_download
    print(f"Téléchargement de {HF_REPO}…")
    snapshot_download(
        repo_id=HF_REPO,
        local_dir=str(CACHE),
        ignore_patterns=["*.md", ".gitattributes"],
    )
    ensure_ndarray_manifest()
    if not shards_ok(CACHE):
        sys.exit("ERREUR : le modèle téléchargé est incomplet.")


def download_wasm(dest: Path) -> None:
    cached = CACHE.parent / (MODEL_ID + "-v0_2_48.wasm")
    if not cached.is_file() or cached.stat().st_size < 100_000:
        print("Téléchargement de la bibliothèque WebGPU…")
        with urllib.request.urlopen(WASM_URL, timeout=120) as r:
            data = r.read()
        if data[:4] != b"\0asm":
            sys.exit("ERREUR : le fichier .wasm téléchargé n'est pas valide.")
        cached.write_bytes(data)
    shutil.copy2(cached, dest)


def main() -> None:
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    for name in SITE_FILES:
        shutil.copy2(ROOT / name, SITE / name)

    download_model()
    model_dir = SITE / "models" / MODEL_ID / "resolve" / "main"
    shutil.copytree(CACHE, model_dir, ignore=shutil.ignore_patterns(".cache"))
    # Le nom contient la version : un navigateur ne réutilisera jamais un ancien .wasm en cache.
    download_wasm(SITE / "models" / (MODEL_ID + "-v0_2_48.wasm"))

    total = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file())
    print(f"Taille du site : {total / 1e6:.0f} Mo")
    if total > PAGES_LIMIT:
        sys.exit("ERREUR : le site dépasse la limite de 1 Go de GitHub Pages.")
    for need in ["mlc-chat-config.json", "ndarray-cache.json", "tokenizer.json"]:
        if not (model_dir / need).is_file():
            sys.exit(f"ERREUR : fichier du modèle manquant : {need}")
    print("Site prêt.")


if __name__ == "__main__":
    main()
