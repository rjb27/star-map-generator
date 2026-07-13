# Star Map Generator
A Python script that shows you exactly what the night sky looked like (or will look like) from any location on Earth, at any date and time.

![star map example](star_map.png)

## What it does

You enter a latitude/longitude, a date, a time, and your timezone. The script pulls real star data from the Hipparcos catalog (~118,000 stars) and calculates which ones were actually above the horizon at that exact moment and location — then plots it as a sky map. A few constellations (Orion, Big Dipper, Cassiopeia) get drawn in if they're visible, with the brightest stars labeled.

## Setup

```bash
pip install skyfield matplotlib numpy pandas
```

## Running it

```bash
python star_map.py
```

It'll ask for your coordinates, date, time, and timezone (e.g. `Asia/Kolkata`). First run downloads two data files (star catalog + ephemeris) — a few MB, only happens once. Output saves as `star_map.png`.

## Some notes on how it works

- Stars are filtered to magnitude ≤ 5 (visible to the naked eye) *before* calculating positions — a few catalog entries have missing data that crashes the position calculation otherwise
- Local time gets converted to UTC internally since that's what the astronomy calculations need
- Only 3 constellations are mapped so far — more can be added by dropping HIP number pairs into the `constellations` dictionary in the code

## Built with

Skyfield, the Hipparcos star catalog, JPL's DE421 ephemeris, matplotlib, pandas, numpy

## Possible future improvements

- Model atmospheric refraction and light pollution for a more realistic view of what's actually visible from a given spot
- Scale star size on the plot based on brightness (currently all stars render as the same size)
- Add more constellations beyond the current 3 (Orion, Big Dipper, Cassiopeia) - easy to do by adding HIP number pairs to the 'constellations' dictionary
- Warn the user if they enter a daytime hour, since the sun would wash out any stars that are technically "above the horizon"