from pathlib import Path

EPS = "ε"
FIM = "$"
ARQUIVO_G2 = Path(__file__).resolve().parent / "gramatica.txt"

# Token do lexer real da ABT -> terminal de G2. Os demais tokens (operadores e pontuação) têm tipo == lexema.
TERMINAL_DE = {"IDENT": "id", "NUMBER": "num", "SHOW": "mostrar", "IF": "se", "ELSE": "senao",
               "FOR": "para", "EACH": "cada", "IN": "em"}


class Gramatica:
    def __init__(self, texto, nome="G2"):
        self.nome = nome
        self.regras = []          # [(A, (X1..Xn))]; produção vazia = ()
        self.nts = []
        for linha in texto.splitlines():
            linha = linha.strip()
            if not linha or linha.startswith("#"):
                continue
            esq, dir_ = [p.strip() for p in linha.split("->", 1)]
            if esq not in self.nts:
                self.nts.append(esq)
            for alt in dir_.split(" | "):
                simbolos = tuple(alt.split())
                self.regras.append((esq, () if simbolos == (EPS,) else simbolos))
        self.inicial = self.nts[0]
        self.terminais = []
        for _, rhs in self.regras:
            for s in rhs:
                if s not in self.nts and s not in self.terminais:
                    self.terminais.append(s)

    def texto_regra(self, i):
        a, rhs = self.regras[i - 1]
        return "%s → %s" % (a, " ".join(rhs) if rhs else EPS)


def anulaveis(g):
    nul, mudou = set(), True
    while mudou:
        mudou = False
        for a, rhs in g.regras:
            if a not in nul and all(s in nul for s in rhs):
                nul.add(a)
                mudou = True
    return nul


def first_de_seq(g, seq, first, nul):
    """FIRST de uma sequência de símbolos e se ela é anulável."""
    out = set()
    for s in seq:
        out |= first[s] if s in g.nts else {s}
        if s not in nul:
            return out, False
    return out, True


def first_follow(g):
    nul = anulaveis(g)
    first = {a: set() for a in g.nts}
    mudou = True
    while mudou:
        mudou = False
        for a, rhs in g.regras:
            f, _ = first_de_seq(g, rhs, first, nul)
            if not f <= first[a]:
                first[a] |= f
                mudou = True
    follow = {a: set() for a in g.nts}
    follow[g.inicial].add(FIM)
    mudou = True
    while mudou:
        mudou = False
        for a, rhs in g.regras:
            for i, s in enumerate(rhs):
                if s in g.nts:
                    f, tudo = first_de_seq(g, rhs[i + 1:], first, nul)
                    novo = f | (follow[a] if tudo else set())
                    if not novo <= follow[s]:
                        follow[s] |= novo
                        mudou = True
    return nul, first, follow


def tabela_m(g, first, follow, nul):
    """M[(A, t)] = [(produção, origem)], origem = 'FIRST' (t ∈ FIRST(α)) ou 'FOLLOW' (α anulável e t ∈ FOLLOW(A))."""
    M = {}
    for i, (a, rhs) in enumerate(g.regras, start=1):
        f, tudo = first_de_seq(g, rhs, first, nul)
        for t in f:
            M.setdefault((a, t), []).append((i, "FIRST"))
        if tudo:
            for t in follow[a]:
                M.setdefault((a, t), []).append((i, "FOLLOW"))
    conflitos = sorted((a, t, [p for p, _ in ps]) for (a, t), ps in M.items() if len(ps) > 1)
    return M, conflitos


class G2:
    """Gramática carregada com FIRST, FOLLOW e M calculados (uma vez)."""

    def __init__(self, texto=None):
        self.g = Gramatica(texto if texto is not None else ARQUIVO_G2.read_text(encoding="utf-8"))
        self.nul, self.first, self.follow = first_follow(self.g)
        self.M, self.conflitos = tabela_m(self.g, self.first, self.follow, self.nul)

    def para_dict(self):
        g = self.g
        colunas = sorted(g.terminais) + [FIM]
        return {
            "nome": g.nome,
            "inicial": g.inicial,
            "terminais": list(g.terminais),
            "nao_terminais": list(g.nts),
            "producoes": [{"n": i, "esq": a, "dir": list(rhs), "texto": g.texto_regra(i)}
                          for i, (a, rhs) in enumerate(g.regras, start=1)],
            "anulaveis": sorted(self.nul),
            "first": {a: sorted(self.first[a]) for a in g.nts},
            "follow": {a: sorted(self.follow[a]) for a in g.nts},
            "colunas": colunas,
            "tabela_m": [{"nt": a, "terminal": t, "producoes": [p for p, _ in ps], "origem": [o for _, o in ps]}
                         for (a, t), ps in sorted(self.M.items())],
            "conflitos": [{"nt": a, "terminal": t, "producoes": ps} for a, t, ps in self.conflitos],
            "ll1": not self.conflitos,
            "celulas": len(self.M),
        }



def analisar(texto):
    gram = G2()
    fita = texto.split() + [FIM]
    pilha = [FIM, gram.g.inicial]
    pos = 0
    passos = ["Passo\tPilha\tEntrada\tConsulta\tAção", "1\tPrograma $\t" + " ".join(fita) + "\t-\tInicialização"]
    while pilha:
        topo, atual = pilha[-1], fita[pos]
        estado = " ".join(reversed(pilha)) + "\t" + " ".join(fita[pos:])
        consulta = "-"
        if topo == atual == FIM and pos == len(fita)-1:
            passos.append(str(len(passos)) + "\t" + estado + "\t-\tAceita")
            return True, passos
        if topo in gram.g.nts:
            consulta = f"M[{topo},{atual}]"
            cel = gram.M.get((topo, atual), [])
            if len(cel) != 1:
                acao = "ERRO: célula vazia ou conflito"
            else:
                n = cel[0][0]
                pilha.pop()
                pilha.extend(reversed(gram.g.regras[n-1][1]))
                acao = f"({n}) " + gram.g.texto_regra(n)
        elif topo == atual and topo != FIM:
            pilha.pop()
            pos += 1
            acao = "Casa " + atual
        else:
            acao = f"ERRO: esperado {topo}, encontrado {atual}"
        passos.append(str(len(passos)) + "\t" + estado + "\t" + consulta + "\t" + acao)
        if acao.startswith("ERRO"):
            return False, passos
    return False, passos
