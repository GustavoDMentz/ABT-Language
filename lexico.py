import re

# Apêndice A: aliases agrupados por terminal canônico.
GRUPOS = {
    "maior": "above maior", "e": "and e", "media": "average media média",
    "menor": "below menor", "cada": "cada each", "senao": "else senao senão",
    "falso": "false falso", "para": "for para", "funcao": "funcao function função",
    "se": "if se", "em": "em in", "é": "is é", "de": "de of",
    "ou": "or ou", "retornar": "retornar return", "mostrar": "mostrar show",
    "soma": "soma sum", "que": "que than", "verdadeiro": "true verdadeiro",
    "usar": "usar", "valor": "valor value", "onde": "onde where",
}
RESERVADAS = {palavra: terminal for terminal, grupo in GRUPOS.items()
              for palavra in grupo.split()}
PADROES = {
    "id": r"[^\W\d]\w*", "num": r"\d+(?:\.\d+)?",
    "texto": r'"(?:\\.|[^"\\])*"',
}
SIMBOLOS = "=+-*/^><{}[],;()."

def transicao(estado, c):
    letra = bool(re.fullmatch(r"[^\W\d]", c))
    digito = bool(re.fullmatch(r"\d", c))
    if estado == "inicio":
        if letra: return "id"
        if digito: return "int"
        if c == '"': return "aspas"
        if c in SIMBOLOS or c == "!": return c
    elif estado == "id" and re.fullmatch(r"\w", c): return "id"
    elif estado == "int":
        if digito: return "int"
        if c == ".": return "decimal"
    elif estado == "decimal" and digito: return "real"
    elif estado == "real" and digito: return "real"
    elif estado == "aspas":
        if c == '"': return "texto"
        if c == "\\": return "escape"
        return "aspas"
    elif estado == "escape": return "aspas"
    elif estado in ("=", "!", ">", "<") and c == "=": return estado + "="
    return None

FINAIS = set(SIMBOLOS) | {"id", "int", "real", "texto", "==", "!=", ">=", "<="}

def analisar(texto):
    tokens = []
    for linha, trecho in enumerate(texto.splitlines(), 1):
        pos = 0
        while pos < len(trecho):
            if trecho[pos] == "#": break
            if trecho[pos].isspace():
                pos += 1
                continue
            estado, fim, final = "inicio", pos, None
            for j in range(pos, len(trecho)):
                estado = transicao(estado, trecho[j])
                if estado is None: break
                if estado in FINAIS:
                    fim, final = j + 1, estado
            if final is None:
                raise ValueError(f"Erro léxico em {linha}:{pos+1}: {trecho[pos]}")
            lexema = trecho[pos:fim]
            tipo = "num" if final in ("int", "real") else final
            regex = PADROES.get(tipo, re.escape(lexema))
            if tipo == "id":
                tipo = RESERVADAS.get(lexema.lower(), "id")
                regex += ("; não reservada" if tipo == "id" else
                          "; reservada: " + GRUPOS[tipo])
            tokens.append((tipo, lexema, regex, linha, pos+1))
            pos = fim
    return tokens

def exportar(tokens, pasta):
    linhas = ["Token\tLexema\tRegex\tLinha\tColuna"]
    linhas += ["\t".join(map(str,t)) for t in tokens]
    linhas += ["", "Identificadores", "Nome\tLinhas"]
    nomes, numeros = {}, {}
    for tipo, lexema, _, linha, _ in tokens:
        if tipo == "id": nomes.setdefault(lexema, []).append(str(linha))
        if tipo == "num": numeros.setdefault(lexema, []).append(str(linha))
    linhas += [nome + "\t" + ", ".join(locais) for nome, locais in nomes.items()]
    linhas += ["", "Números", "Literal\tCategoria\tLinhas\tQuantidade"]
    linhas += [n + "\t" + ("real" if "." in n else "inteiro") + "\t" +
               ", ".join(locais) + "\t" + str(len(locais)) for n, locais in numeros.items()]
    (pasta/"tokens_simbolos.txt").write_text("\n".join(linhas)+"\n", encoding="utf-8")
    normal = {}
    for tipo, _, _, linha, _ in tokens:
        normal.setdefault(linha, []).append(tipo)
    (pasta/"codigo_normalizado.txt").write_text("\n".join(" ".join(normal.get(n,[])) for n in range(1,max(normal,default=0)+1))+"\n", encoding="utf-8")
