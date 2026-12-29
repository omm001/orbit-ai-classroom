"""One-command setup and launch for the free local AI classroom."""
import argparse
from hashlib import sha256
from http.client import HTTPException
import os
from pathlib import Path
import subprocess
import sys
import venv

import get_model


ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".orbit-venv"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS = ROOT / "requirements.txt"
STAMP = ENV / ".orbit-dependencies"
HELP = "For instant study without installing anything, open Orbit.html."


def ready():
    if not PYTHON.is_file() or not STAMP.is_file():
        return False
    return STAMP.read_text().strip() == sha256(REQUIREMENTS.read_bytes()).hexdigest()


def install():
    print("Preparing a private Python environment in .orbit-venv …", flush=True)
    if not PYTHON.exists():
        venv.EnvBuilder(with_pip=True).create(ENV)
    env = os.environ.copy()
    env.setdefault("CMAKE_BUILD_PARALLEL_LEVEL", "2")
    subprocess.run([str(PYTHON), "-m", "pip", "install", "--disable-pip-version-check",
                    "-r", str(REQUIREMENTS)], check=True, cwd=ROOT, env=env)
    subprocess.run([str(PYTHON), "-c", "import llama_cpp, ctranslate2, sentencepiece"],
                   check=True, cwd=ROOT)
    STAMP.write_text(sha256(REQUIREMENTS.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default=3000, type=int, help="Local port (default 3000)")
    parser.add_argument("--no-browser", action="store_true", help="Print the address without opening a tab")
    parser.add_argument("--yes", action="store_true", help="Approve installing packages and downloading the models")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Choose a port between 1 and 65535.")
    if sys.version_info < (3, 10):
        parser.error("Use Python 3.10 or newer. Python 3.12 is recommended.")
    print("Orbit AI Classroom\nChecking local files …", flush=True)
    packages = ready()
    model = get_model.verified(get_model.MODEL)
    languages = all(get_model.language_ready(pair) for pair in get_model.LANGUAGE_PACKS)
    if not (packages and model and languages):
        print("First-time setup installs missing packages and local models in this folder.\n"
              "Qwen and the Hindi language packs total about 1.33 GB. You can stop and rerun setup.\n"
              "No API key is needed. Your study notes stay on this computer with Orbit AI.")
        if not args.yes and input("Continue with setup? [y/N] ").strip().lower() not in ("y", "yes"):
            print(HELP)
            return 0
        if not packages:
            try:
                install()
            except subprocess.CalledProcessError:
                print("The Python packages could not be installed. See README.md for build tools and manual setup.",
                      file=sys.stderr)
                print(HELP, file=sys.stderr)
                return 1
        if not model:
            get_model.main()
        if not languages:
            get_model.install_languages()
    print("Loading your AI teacher …", flush=True)
    command = [str(PYTHON), str(ROOT / "server.py"), "--port", str(args.port)]
    if not args.no_browser:
        command.append("--open-browser")
    return subprocess.call(command, cwd=ROOT)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nOrbit stopped. Run the same command to resume.")
        raise SystemExit(130) from None
    except (OSError, HTTPException, subprocess.SubprocessError) as exc:
        print(f"Setup stopped. {exc}\nRetry with the same command. {HELP}", file=sys.stderr)
        raise SystemExit(1) from None
