# ABT — Trabalho de Linguagens Formais e Autômatos

Implementação dos analisadores léxico e sintático conforme a gramática G2 da parte teórica. Requer Python 3, sem bibliotecas externas.

## 1. Analisador léxico

```bash
python3 ABT.py lexico exemplo.txt
```

Gera `tokens_simbolos.txt` (tabelas de tokens e símbolos) e `codigo_normalizado.txt` (identificadores e números substituídos por `id` e `num`).

## 2. Analisador sintático

```bash
python3 ABT.py sintatico codigo_normalizado.txt
```

Lê o TXT produzido na etapa anterior, consulta a tabela M, gera `passos_analise_sintatica.txt` e informa no console se o código está correto ou indica o primeiro erro.

## Testes

```bash
python3 -m unittest -v
```
