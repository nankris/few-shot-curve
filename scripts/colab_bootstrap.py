"""Run via colab exec -s c125 -f this file after provisioning authorized L4."""
import subprocess,pathlib,time,json
root=pathlib.Path('/content/c125')
(root/'scripts').mkdir(parents=True,exist_ok=True);(root/'results').mkdir(exist_ok=True)
subprocess.check_call(['pip','-q','install','transformers==5.19.0','sentencepiece'])
import torch,transformers
print(torch.__version__,transformers.__version__,torch.cuda.get_device_name(),flush=True)
