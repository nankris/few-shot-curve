# Rounding and historical interpretation

## What and evidence
The earlier rerun's narrative describes its weakest original-prompt draw as all
World with no gain. Saved predictions contain 599 World answers out of 600 and
151 correct answers, compared with 150 at zero-shot. Whole-percent plotting hid
the one-item difference. The initial four-shot 42.4% was a mean across three
sets, not one demonstration draw as later narrative suggested.

## Impact
Small rounding errors became categorical claims. The studies also differ in
test articles and numeric precision, so their gain difference cannot be attributed
to example selection alone. Earlier raw outputs are preserved.

## Fix/status
The revised article avoids these categorical claims. The new comparison reruns
all arms on the same selected articles in bfloat16 and reports uncertainty over
both articles and example sets. Historical float32 scores are kept separate.
