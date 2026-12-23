import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from mesa.core import CAT, TEMPLATES, mask, normalize, prompt, read_document


class Tests(unittest.TestCase):
    def test_templates(self):
        self.assertGreaterEqual(len(TEMPLATES), 14)
        self.assertEqual(len(TEMPLATES), len(CAT["templates"]))
        for item in TEMPLATES.values():
            values = item["values"]
            self.assertEqual(len(values), 7)
            self.assertEqual(len(item["examples"]), 7)
            self.assertTrue(all(values))
            result = prompt(values, "Docente", True)
            self.assertIn("Docente", result)
            self.assertNotIn(values[6], result)
            self.assertIn(values[0], result)

    def test_text(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "texto.txt"
            path.write_text("Reunión del sábado", "utf8")
            self.assertEqual(read_document(path), "Reunión del sábado")

    def test_restore(self):
        for size in [7, 8, 9, 14]:
            data = ["texto"] * size
            self.assertEqual(normalize(data)[:size], data)
            self.assertEqual(len(normalize(data)), 14)

    def test_mask(self):
        self.assertEqual(mask("12.345.678-5 correo@ejemplo.cl +56 9 1234 5678"), " ".join(["[dato oculto]"]*3))

    def test_actions(self):
        self.assertEqual(len(CAT["operations"]), len(CAT["requests"]))
