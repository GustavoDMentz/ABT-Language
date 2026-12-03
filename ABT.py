import argparse
from pathlib import Path
import lexico
import sintatico

def main():
    p = argparse.ArgumentParser()
    p.add_argument("etapa", choices=["lexico", "sintatico"])
    p.add_argument("arquivo", type=Path)
    p.add_argument("--saida", type=Path, default=Path("."))
    a = p.parse_args()
    try:
        texto = a.arquivo.read_text(encoding="utf-8")
        a.saida.mkdir(parents=True, exist_ok=True)
        if a.etapa == "lexico":
            lexico.exportar(lexico.analisar(texto), a.saida)
            print("Análise léxica concluída.")
            print(a.saida / "tokens_simbolos.txt")
            print(a.saida / "codigo_normalizado.txt")
            return 0
        ok, passos = sintatico.analisar(texto)
        (a.saida / "passos_analise_sintatica.txt").write_text(
            "\n".join(passos) + "\n", encoding="utf-8")
        print("Código sintaticamente correto." if ok else "Código sintaticamente incorreto. " + passos[-1].split("\t")[-1])
        return 0 if ok else 1
    except (ValueError, OSError) as e:
        print(e)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
