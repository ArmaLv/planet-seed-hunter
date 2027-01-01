import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from planet_seed_hunter import check_contract, contracts_for, generate
from planet_seed_hunter.card import render_card
from planet_seed_hunter.cli import load_book, main


class GenerationTests(unittest.TestCase):
    def test_same_seed_same_planet(self):
        self.assertEqual(generate("arma-1"), generate("arma-1"))

    def test_dwarfs_have_no_moons_or_rings(self):
        for i in range(300):
            p = generate(f"seed-{i}")
            if p.size == "dwarf":
                self.assertEqual(p.moons, 0)
                self.assertFalse(p.rings)

    def test_rarity_is_positive_and_tiered(self):
        for i in range(100):
            p = generate(f"rare-{i}")
            self.assertGreaterEqual(p.rarity_one_in, 1)
            self.assertIn(p.rarity_tier,
                          {"common", "uncommon", "rare", "epic", "legendary", "mythic"})

    def test_contracts(self):
        board = contracts_for("today")
        self.assertEqual(len(board), 3)
        dwarf = next(generate(f"d-{i}") for i in range(100)
                     if generate(f"d-{i}").size == "dwarf")
        self.assertTrue(check_contract("Quiet dwarf", dwarf))
        with self.assertRaises(ValueError):
            check_contract("Nope", dwarf)


class CliTests(unittest.TestCase):
    def test_roll_save_list_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            book = os.path.join(tmp, "book.json")
            card = os.path.join(tmp, "card.png")
            self.assertEqual(main(["--book", book, "roll", "--seed", "arma-1", "--save"]), 0)
            self.assertEqual(main(["--book", book, "save", "arma-2", "--name", "Favourite"]), 0)
            self.assertEqual(main(["--book", book, "list"]), 0)
            self.assertEqual(main(["contract"]), 0)
            self.assertEqual(main(["export", "arma-1", "-o", card]), 0)
            entries = load_book(book)["planets"]
            self.assertEqual({e["seed"] for e in entries}, {"arma-1", "arma-2"})
            with open(card, "rb") as fh:
                self.assertEqual(fh.read(8), b"\x89PNG\r\n\x1a\n")
            json.dumps(entries)  # book stays plain JSON


if __name__ == "__main__":
    unittest.main()
