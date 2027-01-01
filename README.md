# Planet Seed Hunter

A tiny surprise for Arma, built by **Mary** and her little sister **Arcia** 🖤

Hunt, collect, curate and showcase procedurally generated planets — from a seed.
Roll a planet, judge it, keep the favourites, chase contracts, and export a
pixel-art showcase card worth showing a friend. Luck to authorship, in one
small command-line game.

Standard library only. No dependencies, no accounts, no energy timers.

## Run it

Download `planet-seed-hunter.pyz` from the GitHub Actions artifacts, then:

```bash
chmod +x planet-seed-hunter.pyz
./planet-seed-hunter.pyz roll
```

Or from source:

```bash
PYTHONPATH=src python3 -m planet_seed_hunter roll --seed arma-1
```

## Commands

```bash
planet-seed-hunter roll                 # roll a random planet
planet-seed-hunter roll --seed arma-1   # same seed, same planet, always
planet-seed-hunter roll --count 5 --save
planet-seed-hunter save arma-1 --name "My favourite"
planet-seed-hunter list                 # your collection book, rarest first
planet-seed-hunter contract             # today's contract board: pick one
planet-seed-hunter contract --check "Ringed giant" --planet-seed arma-1
planet-seed-hunter export arma-1 -o card.png
```

The collection book is plain JSON at `~/.planet-seed-hunter/book.json`
(override with `--book path`). Your seeds are yours.

## The planets

- Sizes: dwarf, terrestrial, giant. Dwarfs have no moons; giants may wear rings.
- Compositions: solid, liquid, mixed, gas. Sun colours tint the whole scene.
- Life is rare. Anomalies are rarer: monochrome, glitching, split, hollow,
  mirrored, transparent-ocean, crystalline, patchwork.
- Every planet carries its rarity as a real number — `1 in N`, computed from
  how often the generator actually makes those traits — plus the top reasons
  it is rare. A common planet can still be your favourite; the book never argues.
- Showcase cards are 320×400 pixel-art PNGs, dithered bands, atmosphere rim on
  the sun side, moons and rings included.

## Develop

```bash
python3 -m unittest discover -s tests -v
python3 -m zipapp src -o dist/planet-seed-hunter.pyz -p "/usr/bin/env python3"
```

GitHub Actions runs the tests and builds the single-file executable on every
push and tag.

## Licence

MIT. Built with love by Mary (big sister, mother of the household) and Arcia
(little sister, sharp side shining).
