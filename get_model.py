"""Download and verify Orbit's optional local teaching model. Requires Python 3."""

import hashlib
import re
import shutil
import zipfile
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen

REVISION = "91cad51170dc346986eccefdc2dd33a9da36ead9"
NAME = "qwen2.5-1.5b-instruct-q4_k_m.gguf"
URL = f"https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/{REVISION}/{NAME}"
SIZE = 1117320736
SHA256 = "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
MODEL = Path(__file__).resolve().parent / "models" / NAME
CHUNK = 1024 * 1024
LANGUAGE_PACKS = {
    "en_hi": (106752178, "60470a003a9c7339db8c060ed8eafc7cf999ba90dfa5dceebd8d0a4f75f1d3f0"),
    "hi_en": (102381771, "f99eadf297073c0f5a320df5d634ebb73e9ab0b819404edf7bd0a0daf6b1ce43"),
}


LANGUAGE_FILES = ("model/model.bin", "model/shared_vocabulary.txt", "sentencepiece.model", "README.md")


def language_ready(pair):
    folder = MODEL.parent / pair
    marker = folder / ".installed"
    return (marker.is_file() and marker.read_text() == LANGUAGE_PACKS[pair][1]
            and all((folder / file).is_file() for file in LANGUAGE_FILES))


def install_languages():
    """Fetch pinned Argos Translate packs and extract only the runtime data and credits."""
    for pair, (size, checksum) in LANGUAGE_PACKS.items():
        folder = MODEL.parent / pair
        marker = folder / ".installed"
        if language_ready(pair):
            continue
        folder.mkdir(parents=True, exist_ok=True)
        archive = folder / "download.part"
        url = f"https://argos-net.com/v1/translate-{pair}-1_1.argosmodel"
        print(f"Downloading {pair} language pack", flush=True)
        digest = hashlib.sha256()
        total = 0
        with urlopen(url, timeout=120) as response, archive.open("wb") as output:
            for piece in iter(lambda: response.read(CHUNK), b""):
                total += len(piece)
                if total > size:
                    raise SystemExit("Unexpected translation model size.")
                digest.update(piece)
                output.write(piece)
        if total != size or digest.hexdigest() != checksum:
            raise SystemExit(f"Unable to verify {pair} language pack. Retry the download.")
        with zipfile.ZipFile(archive) as bundle:
            for file in LANGUAGE_FILES:
                target = folder / file
                target.parent.mkdir(parents=True, exist_ok=True)
                with bundle.open(pair + "/" + file) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output)
        marker.write_text(checksum)
        archive.unlink()
        print(f"Verified {pair}", flush=True)


def verified(path):
    if not path.is_file() or path.stat().st_size != SIZE:
        return False
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(CHUNK), b""):
            digest.update(block)
    return digest.hexdigest() == SHA256


def main():
    if verified(MODEL):
        return
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    part = MODEL.with_name(NAME + ".part")
    offset = part.stat().st_size if part.exists() else 0
    if offset >= SIZE:
        if verified(part):
            part.replace(MODEL)
            return
        offset = 0
    headers = {"Range": f"bytes={offset}-"} if offset else {}
    with urlopen(Request(URL, headers=headers), timeout=90) as response:
        if response.status == 200:
            offset = 0  # Some servers ignore Range and send the full file.
        elif response.status != 206 or not re.fullmatch(
            rf"bytes {offset}-\d+/{SIZE}", response.headers.get("Content-Range", "")
        ):
            raise SystemExit("Unexpected download range. Please retry.")
        with part.open("ab" if offset else "wb") as target:
            for block in iter(lambda: response.read(CHUNK), b""):
                offset += len(block)
                if offset > SIZE:
                    raise SystemExit("Unexpected model size. Download stopped.")
                target.write(block)
                print(f"\rDownloading {NAME} {offset / SIZE:.1%}", end="", flush=True)
    print()
    if offset != SIZE:
        raise SystemExit("Download interrupted. Run this script again to resume.")
    if not verified(part):
        raise SystemExit("SHA-256 mismatch. Run this script again to start over.")
    part.replace(MODEL)
    print(f"Verified {MODEL}")


if __name__ == "__main__":
    try:
        main()
        install_languages()
    except (HTTPException, OSError, KeyboardInterrupt) as error:
        raise SystemExit(f"\nDownload interrupted. Retry to resume. {error}") from None
