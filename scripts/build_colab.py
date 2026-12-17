"""Generate notebooks/colab.ipynb: thin Colab launcher that installs voicio from GitHub and runs it on Drive data."""
from nbkit import ROOT, code, md, write_notebook

INTRO = """
# 🎙️ Voicio on Colab
1. `Runtime → Change runtime type`:
   - **T4 GPU** to generate voice-overs;
   - **CPU** is enough if you only need the **Caption** tab (word timestamps); it doesn't use GPU quota.
2. Edit the settings cell below if needed (data folder in your Google Drive).
3. `Runtime → Run all` → open the **`https://….gradio.live`** link at the bottom (works on phone too).

Your voices live in **your** Drive: `<DATA_DIR>/voices/<name>/<expression>.wav + .txt`.
Results go to `<DATA_DIR>/output/<date>/`.

⚠️ Only clone your own voice or voices whose owners agreed. Label published content as AI-generated.
"""

SETTINGS_TEMPLATE = """
# Settings
REPO = 'https://github.com/airizf11/voicio'       # or your fork
REF = '{ref}'                                          # branch or tag
DATA_DIR = '{data_dir}'         # data folder in your Drive
DEFAULT_VOICE = '{voice}'                                    # voice shown first in the UI (optional)
"""

INSTALL = """
import subprocess, sys, torch
GPU = torch.cuda.is_available()
if not GPU:
    print('⚠️ No GPU: starting in Caption-only mode (the voice model is not loaded).\n'
          '   To generate voice-overs: Runtime → Change runtime type → T4 GPU, then Run all again.')
from google.colab import drive
drive.mount('/content/drive')
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', f'git+{REPO}@{REF}'], check=True)
"""

RUN = """
from voicio.cli import main
args = ['--data', DATA_DIR, '--share'] + ([] if GPU else ['--lazy'])
if DEFAULT_VOICE:
    args += ['--default-voice', DEFAULT_VOICE]
main(args)
"""


def build(data_dir: str = "/content/drive/MyDrive/voicio", voice: str = "", ref: str = "main") -> list:
    return [md(INTRO), code(SETTINGS_TEMPLATE.format(data_dir=data_dir, voice=voice, ref=ref)), code(INSTALL), code(RUN)]


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    p = argparse.ArgumentParser(description="Generate the Colab launcher (defaults = public notebook in repo).")
    p.add_argument("--data-dir", default="/content/drive/MyDrive/voicio")
    p.add_argument("--voice", default="")
    p.add_argument("--ref", default="main", help="git branch or tag to install")
    p.add_argument("--out", type=Path, default=ROOT / "notebooks" / "colab.ipynb")
    a = p.parse_args()
    write_notebook(build(a.data_dir, a.voice, a.ref), a.out.resolve())
