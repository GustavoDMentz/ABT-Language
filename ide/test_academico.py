import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import academico


class AcademicoTest(unittest.TestCase):
    def test_txt_e_fonte_da_sintaxe(self):
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            arquivo = pasta / "codigo_normalizado.txt"
            arquivo.write_text("id = num\nmostrar id + num\n", encoding="utf-8")
            self.assertTrue(academico.sintatico(arquivo, pasta))
            arquivo.write_text("id = num + * num\nmostrar )\n", encoding="utf-8")
            self.assertFalse(academico.sintatico(arquivo, pasta))
            self.assertIn("Primeiro erro", (pasta / "resultado_sintatico.txt").read_text(encoding="utf-8"))
            self.assertEqual(1, (pasta / "passos_analise_sintatica.txt").read_text(encoding="utf-8").count("ERRO:"))

    def test_fim_injetado(self):
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            arquivo = pasta / "entrada.txt"
            arquivo.write_text("id = num $ mostrar id", encoding="utf-8")
            self.assertFalse(academico.sintatico(arquivo, pasta))

    def test_lexico_exporta(self):
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            arquivo = pasta / "entrada.txt"
            arquivo.write_text("a = 2\n", encoding="utf-8")
            bruto = {"tokens": [
                dict(tipo="IDENT", lexema="a", linha=1, coluna=1),
                dict(tipo="=", lexema="=", linha=1, coluna=3),
                dict(tipo="NUMBER", lexema="2", linha=1, coluna=5)],
                "reservadas": [], "embutidos": []}
            with patch("academico.ler_lexer", return_value=bruto):
                academico.lexico(arquivo, pasta)
            normal = pasta / "codigo_normalizado.txt"
            self.assertEqual("id = num\n", normal.read_text(encoding="utf-8"))
            self.assertTrue(academico.sintatico(normal, pasta))
            self.assertIn("a\tvariável", (pasta / "tokens_simbolos.txt").read_text(encoding="utf-8"))
