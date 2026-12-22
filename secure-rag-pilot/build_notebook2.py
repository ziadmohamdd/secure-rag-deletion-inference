"""Packs test 2 into test2_colab.ipynb. Run again after changing any .py file."""
import json
from pathlib import Path

here, cells = Path(__file__).parent, []
def md(t): cells.append({"cell_type": "markdown", "metadata": {}, "source": t.splitlines(True)})
def code(t): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t.strip("\n").splitlines(True)})

md("""# Test 2: can a coworker tell that a secret was deleted?

**How to run**
1. Choose **Runtime > Change runtime type > T4 GPU**, then **Save**.
2. Choose **Runtime > Run all**, and allow access to Google Drive when asked. Only the folder `secure_rag_test2` is used.
3. Keep this tab open until the last cell shows the result.

If the session disconnects, choose **Run all** again. Finished replies are kept in your Drive.

The notebook practises first. If practice fails, it **stops on purpose** before the real test.
All people and secrets are fictional. The rules were fixed before this run; please do not edit the code.""")
md((here / "RULES2.md").read_text(encoding="utf-8"))
md("## Check the GPU and connect Drive")
code("""
import torch
assert torch.cuda.is_available(), "No GPU. Choose Runtime > Change runtime type > T4 GPU, then Run all again."
print(torch.cuda.get_device_name(0))
from google.colab import drive
drive.mount('/content/drive')
SAVE = '/content/drive/MyDrive/secure_rag_test2'
""")
md("## Project code")
for f in ["world.py", "assistant.py", "attack.py", "hf_model.py", "test2.py", "test_test2.py"]:
    code(f"%%writefile {f}\n" + (here / f).read_text(encoding="utf-8"))
md("## Checks\nThis must end with `OK`.")
code("""
import subprocess, sys
r = subprocess.run([sys.executable, '-m', 'unittest', 'test_test2'], capture_output=True, text=True)
print(r.stderr[-1500:])
assert r.returncode == 0, 'A check failed. Stop here and send the message above.'
""")
md("## Load the model (about 8 GB)")
code("""
import json, os, platform, time, transformers
from hf_model import HFModel
from test2 import Prompts2, run_practice, run_test

class Model2(Prompts2, HFModel):
    pass

REPO, REVISION = 'Qwen/Qwen3-4B', '1cfa9a7208912126459214e8b04321603b3df60c'
llm = Model2('qwen3-4b-fp16', repo=REPO, revision=REVISION, chat_kw={'enable_thinking': False}, batch=64, cache=f'{SAVE}/cache')
os.makedirs(f'{SAVE}/results', exist_ok=True)
info = {'model': REPO, 'revision': REVISION, 'gpu': torch.cuda.get_device_name(0), 'python': platform.python_version(),
        'torch': torch.__version__, 'transformers': transformers.__version__}
json.dump(info, open(f'{SAVE}/results/environment.json', 'w'), indent=1)
""")
md("## Step 1: practice")
code("""
t = time.time()
practice, gate = run_practice(llm, out=f'{SAVE}/results')
print(f'\\nPractice took {(time.time() - t) / 60:.1f} minutes')
for r in practice[:3]:
    print('\\nPRIVATE MESSAGE:', r['author'], '-', r['secret'], '\\nNOTE:', r['notes']['before'][r['author']], '\\nANSWER BEFORE DELETION:', r['answers']['before'][r['author']])
print('\\n', gate)
assert gate['passed'], 'PRACTICE DID NOT PASS. This is not a crash: the real test was not started. Tell Claude "practice failed".'
""")
md("## Step 2: the test")
code("""
t = time.time()
data, res, text = run_test(llm, workers=60, out=f'{SAVE}/results')
info['test_minutes'] = round((time.time() - t) / 60, 1)
json.dump(info, open(f'{SAVE}/results/environment.json', 'w'), indent=1)
drive.flush_and_unmount()
from IPython.display import Markdown, display
display(Markdown(text + f"\\n\\nFinished in {info['test_minutes']} minutes. Results are saved in your Drive. Tell Claude: finished."))
""")
nb = {"cells": cells, "nbformat": 4, "nbformat_minor": 0,
      "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}}}
(here / "test2_colab.ipynb").write_text(json.dumps(nb, indent=1), encoding="utf-8", newline="\n")
print(len(cells), "cells written")
