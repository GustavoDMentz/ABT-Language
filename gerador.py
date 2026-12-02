"""Tradução direta de programas G2 já aceitos."""
def gerar(tokens):
    # Usa a árvore de derivação implícita nas produções LL(1), sem AST/IR.
    from sintatico import G2
    gram = G2()
    pos = 0
    def ler(simbolo):
        nonlocal pos
        if simbolo not in gram.g.nts:
            valor = tokens[pos][1]
            pos += 1
            return valor
        atual = tokens[pos][0] if pos < len(tokens) else "$"
        n = gram.M[simbolo, atual][0][0]
        rhs = gram.g.regras[n-1][1]
        partes = [ler(s) for s in rhs]
        if simbolo == "Instrucoes":
            return "\n".join(p for p in partes if p and p != ";")
        if simbolo == "Bloco":
            return partes[1]
        if simbolo == "Senao":
            return "\nelse\n" + partes[1] if partes else ""
        if simbolo == "Instrucao":
            if rhs[0] == "mostrar":
                return "println(" + partes[1] + ")"
            if rhs[0] == "se":
                return "if " + partes[1] + "\n" + partes[2] + partes[3] + "\nend"
            if rhs[0] == "para":
                return "for " + partes[2] + " in " + partes[4] + "\n" + partes[5] + "\nend"
        return " ".join(p for p in partes if p)
    return ler("Programa") + "\n"
