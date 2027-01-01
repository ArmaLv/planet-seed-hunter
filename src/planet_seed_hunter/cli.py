"""Command line interface: roll, save, list, contract, export."""
from __future__ import annotations

import argparse
import json
import os
import secrets
import sys

from .card import render_card
from .core import check_contract, contracts_for, generate

DEFAULT_BOOK = os.path.expanduser("~/.planet-seed-hunter/book.json")


def load_book(path: str) -> dict:
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return {"planets": []}


def save_book(path: str, book: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(book, fh, indent=2)


def describe(p) -> str:
    bits = [p.size, p.composition, f"{p.sun_colour} sun", f"{p.moons} moon(s)"]
    if p.rings:
        bits.append("rings")
    if p.life:
        bits.append("LIFE")
    if p.anomaly:
        bits.append(p.anomaly)
    reasons = ", ".join(p.rarity_reasons) or "a quiet, honest planet"
    return (f"{p.name}  [{p.seed}]\n  {' · '.join(bits)}\n"
            f"  {p.rarity_tier} · 1 in {p.rarity_one_in:,} · {reasons}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="planet-seed-hunter",
                                     description="Hunt, collect and showcase seeded planets.")
    parser.add_argument("--book", default=DEFAULT_BOOK, help="collection book JSON path")
    sub = parser.add_subparsers(dest="cmd", required=True)

    roll = sub.add_parser("roll", help="roll one or more planets")
    roll.add_argument("--seed", help="seed to roll (default: random)")
    roll.add_argument("--count", type=int, default=1)
    roll.add_argument("--json", action="store_true")
    roll.add_argument("--save", action="store_true", help="save rolled planets to the book")

    save = sub.add_parser("save", help="save a seed to the collection book")
    save.add_argument("seed")
    save.add_argument("--name", help="your name for it; favourites are personal")

    sub.add_parser("list", help="list the collection book")

    contract = sub.add_parser("contract", help="show contracts, or check one against a seed")
    contract.add_argument("--seed", default="today", help="contract board seed")
    contract.add_argument("--check", metavar="NAME", help="contract name to check")
    contract.add_argument("--planet-seed", help="planet seed to check against")

    export = sub.add_parser("export", help="export a showcase PNG card")
    export.add_argument("seed")
    export.add_argument("-o", "--out", default="planet-card.png")

    args = parser.parse_args(argv)

    if args.cmd == "roll":
        planets = [generate(args.seed if args.seed and args.count == 1
                            else f"{args.seed or secrets.token_hex(4)}-{i}" if args.seed
                            else secrets.token_hex(4))
                   for i in range(args.count)]
        if args.save:
            book = load_book(args.book)
            known = {p["seed"] for p in book["planets"]}
            book["planets"] += [p.to_dict() for p in planets if p.seed not in known]
            save_book(args.book, book)
        print(json.dumps([p.to_dict() for p in planets], indent=2) if args.json
              else "\n\n".join(describe(p) for p in planets))
    elif args.cmd == "save":
        planet = generate(args.seed)
        entry = planet.to_dict()
        if args.name:
            entry["favourite_name"] = args.name
        book = load_book(args.book)
        book["planets"] = [p for p in book["planets"] if p["seed"] != args.seed] + [entry]
        save_book(args.book, book)
        print(f"Saved to the book:\n{describe(planet)}")
    elif args.cmd == "list":
        book = load_book(args.book)
        if not book["planets"]:
            print("The book is empty. Roll something beautiful: planet-seed-hunter roll")
        for entry in sorted(book["planets"], key=lambda p: -p["rarity_one_in"]):
            label = entry.get("favourite_name") or entry["name"]
            print(f"{label}  [{entry['seed']}]  {entry['rarity_tier']}  "
                  f"1 in {entry['rarity_one_in']:,}  {entry['size']} {entry['composition']}")
    elif args.cmd == "contract":
        if args.check:
            if not args.planet_seed:
                parser.error("contract --check needs --planet-seed")
            planet = generate(args.planet_seed)
            ok = check_contract(args.check, planet)
            print(f"{'Complete' if ok else 'Not yet'}: {args.check} vs {planet.name} [{planet.seed}]")
            return 0 if ok else 1
        print("Contracts on the board (pick one, abandon freely):")
        for name in contracts_for(args.seed):
            print(f"  - {name}")
    elif args.cmd == "export":
        planet = generate(args.seed)
        render_card(planet, args.out)
        print(f"Showcase card written: {args.out}\n{describe(planet)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
