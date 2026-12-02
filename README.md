# ABT acadêmica

Python 3, sem dependências. Execute `python main.py exemplo.txt --saida entrega`. O lexer grava dois TXT; o parser lê o normalizado e usa a tabela M calculada da G2. O gerador traduz diretamente as produções aceitas para Julia, sem executar. Para analisar somente o TXT: `python main.py entrega/codigo_normalizado.txt --sintatico --saida entrega`. Testes: `python -m unittest -v`. Use uma pasta nova a cada execução. Recorte G2 em português, sem semântica ou garantia de execução Julia para identificadores reservados de Julia. Versão completa: branch archive/abt-completa-0.15.0.
