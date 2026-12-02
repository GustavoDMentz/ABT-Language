"""Análises léxica e sintática G2, sem executar o programa."""
import argparse
import json
import re
from pathlib import Path

import g2
import inspecao
import processos

LEXER = '''
using ABT, JSON
try
    ts = ABT.tokenize(read(ARGS[1], String))
    println(JSON.json(Dict("tokens" => [Dict("tipo"=>t.kind, "lexema"=>t.lexeme,
        "linha"=>t.line, "coluna"=>t.col) for t in ts],
        "reservadas"=>[Dict("lexema"=>k,"token"=>v) for (k,v) in ABT.KEYWORDS],
        "embutidos"=>collect(ABT.ABT_STDLIB_NAMES))))
catch err
    println(JSON.json(Dict("erro"=>sprint(showerror, err))))
end
'''


def ler_lexer(arquivo):
    raiz = processos.raiz_da_abt()
    if raiz is None:
        raise ValueError("Instalação ABT não encontrada; defina ABT_RAIZ.")
    julia, env = processos.localizar_julia(raiz)
    if julia is None:
        raise ValueError("Julia não encontrada.")
    proc = processos.iniciar_exe(julia, ["--startup-file=no", "--compile=yes",
        "--project=" + str(raiz), "-e", LEXER, str(arquivo.resolve())],
        str(arquivo.resolve().parent), env)
    stdout, stderr, codigo, timeout = processos.esperar(proc, 60)
    if timeout or codigo:
        raise ValueError("Falha no lexer: " + stderr.decode("utf-8", errors="replace"))
    return json.loads(stdout.decode("utf-8"))


def gravar(pasta, nome, texto):
    (pasta / nome).write_text(texto, encoding="utf-8")


def lexico(arquivo, pasta):
    codigo = arquivo.read_text(encoding="utf-8")
    bruto = ler_lexer(arquivo)
    if "erro" in bruto:
        raise ValueError(bruto["erro"])
    tokens = inspecao.montar_tokens(bruto["tokens"], bruto["reservadas"], codigo)
    tokens = [t for t in tokens if not t["eof"] and not t["sintetico"]]
    simbolos = inspecao.tabela_simbolos(tokens, bruto["embutidos"])["usuario"]
    linhas = ["Token\tLexema\tPadrão\tLinha\tColuna"]
    for t in tokens:
        linhas.append("\t".join(str(t[k]) for k in ("tipo", "lexema", "regra", "linha", "coluna")))
    linhas.extend(["", "Símbolos definidos pelo usuário", "Nome\tCategoria\tDefinições\tUsos"])
    for s in simbolos:
        if s["definicoes"]:
            def pos(ocorrencias):
                return ", ".join("%s:%s" % (o["linha"], o["coluna"]) for o in ocorrencias)
            linhas.append("\t".join([s["nome"], s["categoria"], pos(s["definicoes"]), pos(s["usos"])]))
    gravar(pasta, "tokens_simbolos.txt", "\n".join(linhas) + "\n")
    # Terminais canônicos G2; aliases em inglês são normalizados.
    # Símbolos fora de G2 permanecem inválidos, sem confundir textos com id/num.
    gram = g2.G2()
    por_linha = {}
    for t in tokens:
        terminal = g2.terminal_do_token(t["tipo"])
        if terminal not in gram.g.terminais:
            terminal = "FORA_G2:" + t["tipo"]
        por_linha.setdefault(t["linha"], []).append(terminal)
    normal = "\n".join(" ".join(por_linha.get(n, []))
                       for n in range(1, max(por_linha, default=0) + 1))
    gravar(pasta, "codigo_normalizado.txt", normal + "\n")


def sintatico(arquivo, pasta):
    # O TXT é a única fonte da fita; não recebe tokens do lexer em memória.
    gram = g2.G2()
    tokens = []
    for linha, texto in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
        for m in re.finditer(r"\S+", texto):
            terminal = m.group()
            # Impede que um $ inserido no TXT encerre a análise prematuramente.
            tipo = terminal if terminal in gram.g.terminais else "INVALIDO:" + terminal
            tokens.append(dict(tipo=tipo, lexema=terminal, linha=linha,
                               coluna=m.start()+1, indice=len(tokens)+1))
    resultado = g2.analisar(gram, tokens)
    linhas = ["Passo\tPilha (topo à esquerda)\tEntrada\tConsulta M\tAção"]
    for p in resultado["passos"]:
        c = p["consulta"]
        consulta = "-" if not c else "M[%s, %s] = %s" % (c["nt"], c["terminal"], c["producoes"])
        linhas.append("\t".join([str(p["n"]), " ".join(p["pilha"]),
                                 " ".join(p["entrada"]), consulta, p["acao"]]))
    gravar(pasta, "passos_analise_sintatica.txt", "\n".join(linhas)+"\n")
    mensagem = "Aceito por G2." if resultado["aceita"] else "Rejeitado por G2. Primeiro erro: " + json.dumps(resultado["erro"], ensure_ascii=False)
    gravar(pasta, "resultado_sintatico.txt", mensagem+"\n")
    print(mensagem)
    return resultado["aceita"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modo", choices=["lexico", "sintatico", "completo"])
    parser.add_argument("arquivo", type=Path)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    args.saida.mkdir(parents=True, exist_ok=True)
    try:
        if args.modo in ("lexico", "completo"):
            lexico(args.arquivo, args.saida)
        if args.modo != "lexico":
            entrada = args.saida / "codigo_normalizado.txt" if args.modo == "completo" else args.arquivo
            return 0 if sintatico(entrada, args.saida) else 1
        return 0
    except (ValueError, OSError) as err:
        parser.exit(2, "Erro: %s\n" % err)


if __name__ == "__main__":
    raise SystemExit(main())
