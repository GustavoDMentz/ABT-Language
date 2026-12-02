# Modo acadêmico mínimo

Na raiz do repositório, com Python 3 e ABT/Julia instalados:

```bash
python3 ide/academico.py lexico ide/exemplos/00_g2_1_expressoes.abt --saida entrega
python3 ide/academico.py sintatico entrega/codigo_normalizado.txt --saida entrega
```

O primeiro comando usa o lexer real e gera tokens_simbolos.txt e codigo_normalizado.txt.
O segundo lê efetivamente esse TXT, calcula a tabela M de G2 e gera
passos_analise_sintatica.txt e resultado_sintatico.txt. Também existe o modo
completo, que executa as duas etapas nessa ordem.

G2 é o recorte acadêmico LL(1), não o parser integral da ABT.
O TXT normalizado contém terminais separados por espaços; aliases são
canonicalizados para português. Símbolos fora do recorte são marcados e
rejeitados. Posições sintáticas referem-se ao TXT normalizado.
Códigos de retorno: 0 sucesso, 1 rejeição sintática, 2 erro léxico ou operacional.
Use uma pasta de saída nova por demonstração para não confundir resultados antigos.

Não há execução, AST, IR, semântica ou geração de código nesse fluxo.
A IDE completa permanece inalterada. Para apresentar, abra os quatro TXT e
ide/g2.txt. Testes: python3 -m unittest discover -s ide -p 'test_academico.py'.
