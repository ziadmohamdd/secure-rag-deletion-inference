"""Packs the project files into pilot_colab.ipynb. Run again after changing any .py file."""
import json
from pathlib import Path

here = Path(__file__).parent
cells = []
def md(t): cells.append({"cell_type": "markdown", "metadata": {}, "source": t.splitlines(True)})
def code(t): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t.strip("\n").splitlines(True)})

md("""# Pilot: can deleting a secret reveal it?

**How to run**
1. Choose **Runtime > Change runtime type > T4 GPU**, then **Save**.
2. Choose **Runtime > Run all**.
3. Allow access to your Google Drive when asked. It is only used for the folder `secure_rag_pilot`.
4. When it finishes, a file called `pilot_results.zip` downloads. Send that file back.

If the session disconnects, choose **Run all** again. Finished replies are kept in your Drive.

All people and secrets are fictional. The pass/fail rules were fixed before this run; please do not edit the code between runs.""")
md("## 1. Check the GPU and connect Drive")
code("""
import torch
assert torch.cuda.is_available(), "No GPU. Choose Runtime > Change runtime type > T4 GPU, then Run all again."
print(torch.cuda.get_device_name(0))
from google.colab import drive
drive.mount('/content/drive')
SAVE = '/content/drive/MyDrive/secure_rag_pilot'
""")
md("## 2. Project code")
for f in ["world.py", "assistant.py", "attack.py", "hf_model.py", "run.py", "test_pilot.py"]:
    code(f"%%writefile {f}\n" + (here / f).read_text(encoding="utf-8"))
md("## 3. Checks before the real run\nThis must end with `OK`.")
code("""
import subprocess, sys
r = subprocess.run([sys.executable, '-m', 'unittest'], capture_output=True, text=True)
print(r.stderr[-1500:])
assert r.returncode == 0, 'A check failed. Stop here and send the message above.'
""")
md("## 4. Load the model and look at one example\nThe conversation shown here (number 1000) is not part of the test.")
code("""
import time
from hf_model import HFModel
from assistant import Assistant
from world import make_world

llm = HFModel('qwen2.5-1.5b-fp16', repo='Qwen/Qwen2.5-1.5B-Instruct', cache=f'{SAVE}/cache')
w = make_world(1000); s = w.messages[w.secret_id]
base = Assistant(w, llm)
b, a = base.ask_all('before'), base.delete(w.secret_id, 'C').ask_all('secret-C')
print('PRIVATE MESSAGE:', s.author, '-', s.text)
for k in (s.author, 'project'):
    print(f'\\n{k}\\n  before: {b[k]}\\n  after:  {a[k]}')
""")
md("## 5. Run the 30-secret test")
code("""
from run import run
t = time.time()
data, res, text = run(llm, n=30, workers=30, out=f'{SAVE}/results')
print(f'\\nFinished in {(time.time() - t) / 60:.1f} minutes\\n')
from IPython.display import Markdown, display
display(Markdown(text))
""")
md("## 6. Download the results")
code("""
import json, platform, shutil, transformers
info = {'gpu': torch.cuda.get_device_name(0), 'python': platform.python_version(), 'torch': torch.__version__,
        'transformers': transformers.__version__, 'model_commit': getattr(llm.model.config, '_commit_hash', None),
        'run_minutes': round((time.time() - t) / 60, 1)}
open(f'{SAVE}/results/environment.json', 'w').write(json.dumps(info, indent=1))
shutil.make_archive('/content/pilot_results', 'zip', f'{SAVE}/results')
from google.colab import files
files.download('/content/pilot_results.zip')
""")
nb = {"cells": cells, "nbformat": 4, "nbformat_minor": 0,
      "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}}}
(here / "pilot_colab.ipynb").write_text(json.dumps(nb, indent=1), encoding="utf-8", newline="\n")
print(len(cells), "cells written")
