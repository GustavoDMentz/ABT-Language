import unittest
import tempfile
from pathlib import Path
import lexico, sintatico, gerador

class Teste(unittest.TestCase):
    def test_gramatica(self):
        g = sintatico.G2()
        self.assertEqual(38,len(g.g.regras))
        self.assertFalse(g.conflitos)
    def test_fluxo(self):
        tokens = lexico.analisar("a = 2\nb = 3\nmostrar a + b * 4")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            lexico.exportar(tokens,p)
            self.assertTrue(sintatico.analisar((p/"codigo_normalizado.txt").read_text())[0])
        self.assertEqual("a = 2\nb = 3\nprintln(a + b * 4)\n",gerador.gerar(tokens))
    def test_erros(self):
        with self.assertRaises(ValueError):
            lexico.analisar("a = @")
        for texto in ["id = num + * num","id = num $ mostrar id"]:
            ok, passos = sintatico.analisar(texto)
            self.assertFalse(ok)
            self.assertEqual(1,sum("ERRO:" in p for p in passos))
    def test_blocos(self):
        t = lexico.analisar("para cada x em [1,2] { se x > 1 { mostrar x } senao { mostrar 0 } }")
        self.assertTrue(sintatico.analisar(" ".join(x[0] for x in t))[0])
        self.assertIn("for x in",gerador.gerar(t))

if __name__ == "__main__":
    unittest.main()
