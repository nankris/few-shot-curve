"""Audit frozen inputs and all saved predictions without loading model weights."""
import collections, hashlib, json, pathlib

root = pathlib.Path(__file__).resolve().parents[1]
out = root / 'results'
data = json.loads((out / 'inputs.json').read_text())
rows = [json.loads(x) for x in (out / 'predictions.jsonl').read_text().splitlines()]
expected = {(k, d, i) for k in [0, 1, 2, 4, 8]
            for d in ([-1] if k == 0 else range(3)) for i in range(300)}
assert len(rows) == len(expected) == 3900
assert {(r['k'], r['draw'], r['item']) for r in rows} == expected
assert len({x['index'] for x in data['test']}) == 300
assert collections.Counter(x['label'] for x in data['test']) == dict.fromkeys(range(4), 75)
for draw in data['draws']:
    assert len({x['index'] for x in draw}) == 8
    for k in [1, 2, 4, 8]:
        counts = collections.Counter(x['label'] for x in draw[:k])
        assert max(counts[c] for c in range(4)) - min(counts[c] for c in range(4)) <= 1
confusions = {}
for r in rows:
    x = data['test'][r['item']]
    assert (r['test_index'], r['truth']) == (x['index'], x['label'])
    assert r['prediction'] == max(range(4), key=lambda j: r['label_logprobs'][j])
    assert r['correct'] == int(r['prediction'] == r['truth'])
    key = f"k{r['k']}_draw{r['draw']}"
    matrix = confusions.setdefault(key, [[0] * 4 for _ in range(4)])
    matrix[r['truth']][r['prediction']] += 1
metadata = json.loads((out / 'metadata.json').read_text())
checks = []
if metadata['prefix_cache']:
    checks = [json.loads(x) for x in (out / 'cache_checks.jsonl').read_text().splitlines()]
    assert len({(x['k'], x['draw']) for x in checks}) == 13
    assert all(x['same_prediction'] for x in checks)
else:
    assert all(r['prefix_tokens'] == 0 for r in rows)
overlap = sorted(set(x['text'] for x in data['test']) &
                 set(x['text'] for d in data['draws'] for x in d))
report = dict(status='PASS', rows=len(rows), conditions=13,
              exact_demonstration_test_text_overlap=len(overlap),
              cache_checks=checks, confusion_matrices=confusions,
              predictions_sha256=hashlib.sha256((out/'predictions.jsonl').read_bytes()).hexdigest())
(out / 'validation.json').write_text(json.dumps(report, indent=2))
print('PASS: 3900 unique predictions; labels, balance, score argmax and scoring mode verified.')
