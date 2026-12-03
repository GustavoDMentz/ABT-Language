import unittest
import tempfile
from pathlib import Path
import lexico, sintatico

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

    def test_referencia(self):
        t = lexico.analisar(Path(__file__).with_name("exemplo.txt").read_text(encoding="utf-8"))
        self.assertEqual(111, len(t))
        self.assertEqual(51, sum(x[0] in ("id", "num") for x in t))
        ok, passos = sintatico.analisar(" ".join(x[0] for x in t))
        self.assertTrue(ok)
        self.assertEqual(445, len(passos)-1)
        self.assertEqual(117, len(sintatico.G2().M))

    def test_alfabeto(self):
        self.assertEqual(46, len(lexico.RESERVADAS))
        self.assertEqual(["mostrar", "num", "-", "num"], [t[0] for t in lexico.analisar("SHOW 5-2")])
        for fonte in ["mostrar 5.", "mostrar .5", "mostrar 2^3", 'mostrar "abc"', "mostrar verdadeiro"]:
            t = lexico.analisar(fonte)
            self.assertFalse(sintatico.analisar(" ".join(x[0] for x in t))[0])
        for fonte in ["!", "$", '"abc']:
            with self.assertRaises(ValueError):
                lexico.analisar(fonte)

    def test_etapas_independentes(self):
        import subprocess
        import sys
        script = Path(__file__).with_name("ABT.py")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            fonte = p / "entrada.txt"
            fonte.write_text("a = 2\nmostrar a", encoding="utf-8")
            def executar(etapa, arquivo):
                return subprocess.run([sys.executable, str(script), etapa, str(arquivo)],
                                      cwd=p, capture_output=True, text=True)
            self.assertEqual(0, executar("lexico", fonte).returncode)
            self.assertTrue((p / "tokens_simbolos.txt").exists())
            self.assertFalse((p / "passos_analise_sintatica.txt").exists())
            normal = p / "codigo_normalizado.txt"
            self.assertEqual(0, executar("sintatico", normal).returncode)
            self.assertTrue((p / "passos_analise_sintatica.txt").exists())
            normal.write_text("id = num + * num", encoding="utf-8")
            self.assertEqual(1, executar("sintatico", normal).returncode)

if __name__ == "__main__":
    unittest.main()
