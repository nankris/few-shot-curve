"""Verify local pinned revision and downloaded weight digest, without loading weights."""
from common import *
def verify():
    result={}
    for name in ['model.safetensors','config.json','tokenizer.json','tokenizer_config.json','merges.txt','vocab.json','generation_config.json']:
        lines=(MODEL/'.cache/huggingface/download'/f'{name}.metadata').read_text().splitlines()
        assert lines[0]==REV,(name,lines[0])
        digest=hashlib.sha256(); gitdigest=hashlib.sha1()
        p=MODEL/name; gitdigest.update(f'blob {p.stat().st_size}\0'.encode())
        with p.open('rb') as f:
            while b:=f.read(1024*1024): digest.update(b); gitdigest.update(b)
        expected=lines[1]; actual=digest.hexdigest() if len(expected)==64 else gitdigest.hexdigest()
        assert actual==expected,(name,'download checksum mismatch')
        result[name]=dict(revision=lines[0],sha256=digest.hexdigest(),download_etag=expected)
    return result
if __name__=='__main__':
    result=verify(); dump(ROOT/'results/model_verification.json',dict(verified_ist=now(),files=result)); print('PASS: local revision and download checksums verified for',len(result),'files')
