import re

PADROES = [
    ("num", r"\d+(?:\.\d+)?"),
    ("id", r"[^\W\d]\w*"),
    ("operador", r"==|!=|>=|<=|[=+*/><{},;\[\]()]"),
]
RESERVADAS = {"mostrar", "se", "senao", "para", "cada", "em"}

def analisar(texto):
    tokens = []
    for linha, trecho in enumerate(texto.splitlines(), 1):
        pos = 0
        while pos < len(trecho):
            if trecho[pos] == "#":
                break
            if trecho[pos].isspace():
                pos += 1
                continue
            for tipo, regex in PADROES:
                m = re.match(regex, trecho[pos:])
                if m:
                    lexema = m.group()
                    terminal = lexema if tipo == "operador" or lexema in RESERVADAS else tipo
                    tokens.append((terminal, lexema, regex, linha, pos+1))
                    pos += len(lexema)
                    break
            else:
                raise ValueError(f"Erro léxico em {linha}:{pos+1}: {trecho[pos]}")
    return tokens

def exportar(tokens, pasta):
    linhas = ["Token\tLexema\tRegex\tLinha\tColuna"]
    linhas += ["\t".join(map(str,t)) for t in tokens]
    linhas += ["", "Símbolos definidos pelo usuário"]
    nomes = {}
    for i,t in enumerate(tokens):
        if t[0] == "id" and ((i+1 < len(tokens) and tokens[i+1][0] == "=") or (i and tokens[i-1][0] == "cada")):
            nomes.setdefault(t[1], []).append(str(t[3]))
    linhas += [nome + "\t" + ", ".join(locais) for nome,locais in nomes.items()]
    (pasta/"tokens_simbolos.txt").write_text("\n".join(linhas)+"\n", encoding="utf-8")
    normal = {}
    for tipo, _, _, linha, _ in tokens:
        normal.setdefault(linha, []).append(tipo)
    (pasta/"codigo_normalizado.txt").write_text("\n".join(" ".join(normal.get(n,[])) for n in range(1,max(normal,default=0)+1))+"\n", encoding="utf-8")
