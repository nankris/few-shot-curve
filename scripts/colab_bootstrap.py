"""Run via colab exec -s fewshot -f this file after provisioning an L4."""
import subprocess,pathlib,time,json
root=pathlib.Path('/content/fewshot')
(root/'scripts').mkdir(parents=True,exist_ok=True);(root/'results').mkdir(exist_ok=True)
subprocess.check_call(['pip','-q','install','transformers==5.19.0','sentencepiece'])
import torch,transformers
print(torch.__version__,transformers.__version__,torch.cuda.get_device_name(),flush=True)
