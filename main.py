import argparse
from pathlib import Path
import lexico
import sintatico
import gerador

def main():
    p = argparse.ArgumentParser()
    p.add_argument("arquivo", type=Path)
    p.add_argument("--saida", type=Path, default=Path("entrega"))
    p.add_argument("--sintatico", action="store_true")
    a = p.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    try:
        if not a.sintatico:
            tokens = lexico.analisar(a.arquivo.read_text(encoding="utf-8"))
            lexico.exportar(tokens, a.saida)
        entrada = a.arquivo if a.sintatico else a.saida/"codigo_normalizado.txt"
        ok, passos = sintatico.analisar(entrada.read_text(encoding="utf-8"))
        (a.saida/"passos_analise_sintatica.txt").write_text("\n".join(passos)+"\n", encoding="utf-8")
        resultado = "Aceito" if ok else passos[-1]
        (a.saida/"resultado_sintatico.txt").write_text(resultado+"\n", encoding="utf-8")
        print(resultado)
        if ok and not a.sintatico:
            (a.saida/"programa.jl").write_text(gerador.gerar(tokens), encoding="utf-8")
        return 0 if ok else 1
    except (ValueError, OSError) as e:
        print(e)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
