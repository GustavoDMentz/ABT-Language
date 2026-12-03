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
