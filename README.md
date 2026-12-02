# ABT — Trabalho de Linguagens Formais e Autômatos

## Objetivo

Implementar os analisadores léxico e sintático conforme a gramática G2 definida na parte teórica do trabalho.

## Execução

Requer Python 3, sem bibliotecas externas.

```bash
python ABT.py exemplo.txt
```

## Arquivos gerados

Na pasta `entrega/`:

- `tokens_simbolos.txt`: tokens, lexemas, expressões regulares, posições e tabela de símbolos.
- `codigo_normalizado.txt`: código com identificadores e números substituídos por `id` e `num`.
- `passos_analise_sintatica.txt`: análise por pilha e consultas à tabela M.
- `resultado_sintatico.txt`: aceitação ou primeiro erro sintático.
- `programa.jl`: tradução direta para Julia, como complemento.

## Testes

```bash
python -m unittest -v
```
