# Black Box Arena

Measure the human decision your security stack cannot see.

Every security stack proves something. A credential proves identity. A sensor proves presence. A model proves calculation. None of them proves judgment.

Black Box Arena is an open simulation harness that measures how authorised people break security controls under pressure, before an attacker finds out. Twenty synthetic personas across five pressure groups, curiosity, authority, fear, greed and status, fatigue and boredom, run against switchable controls. The output is a heatmap showing which pressure breaks which decision and which control is missing.

## Why this exists

AI agents inherit every permission they can call and every mistake their operator can authorise. Banks, hospitals and industrial operators are deploying agents into regulated environments while their human factor testing still consists of a training slide. This project builds the missing instrument: reproducible, synthetic, no customer data, no credentials.

## GDPR guardrails built in

The arena models Articles 5, 25, 32 and 35 as executable guardrails: purpose limitation stops, data minimisation, technical and organisational measures, and a data protection impact assessment boundary before any real employee data is touched. Records of processing, processor agreements and TOMs are part of the design, not paperwork added later.

## Run it

Python 3, no dependencies.

    python3 arena.py

Fixed seeds make every run reproducible. Paired comparison with and without controls uses identical random draws, so the difference you see is the control, not the dice.

## Honest limits

Control strength parameters are assumptions, not measurements on real people. Synthetic personas are a design instrument, not evidence about your workforce. The pilot step is measuring parameters with real teams under a proper legal basis. Anyone selling you a percentage from a simulation without that step is selling decoration.

## Roadmap

LLM driven personas instead of parameter draws. Evaluation harness with scenario packs for banking, hospitals and industrial safety. German GDPR rule pack. OpenSSF aligned supply chain hygiene for the harness itself.

Security that cannot measure the person is decoration.
