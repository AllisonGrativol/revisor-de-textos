# Arquitetura — Revisor de Textos

## Visão geral

MVP funcional (2026-12-17): revisor de português baseado em regras, usando
somente a biblioteca padrão do Python 3. Não é IA nem corretor gramatical
completo. Tudo em `src/main.py`, organizado em funções pequenas e testáveis.

## Componentes (implementados)

- **Regras de detecção** (`revisar`): percorre o texto linha a linha e
  devolve `Problema(linha, tipo, mensagem)` para espaçamento, pontuação,
  maiúsculas, palavra repetida, acentos da lista embutida (`ACENTOS`,
  ~80 palavras), expressões fixas com crase/forma certa (`EXPRESSOES`),
  sugestões de formalidade (`SUGESTOES`, nunca aplicadas sozinhas),
  frases acima do limite e falta de pontuação final.
- **Correção segura** (`corrigir`): aplica só o que é previsível —
  expressões, acentos da lista (preservando caixa alta/inicial),
  remoção de palavra repetida, espaçamento, pontuação e maiúscula de
  início de frase.
- **Estatísticas** (`estatisticas`): palavras, frases, parágrafos, média
  de palavras por frase e uma leitura simples de legibilidade.
- **Relatório** (`relatorio`): texto legível com estatísticas e a lista
  de problemas com número da linha.
- **CLI** (`main`, argparse em português): arquivo `.txt` ou `--texto`,
  `--corrigir`, `-o/--saida` e `--limite-frase`.

## Princípios

- Sem dependências externas e sem rede: o texto nunca sai do computador.
- Honestidade: o relatório avisa que é revisão por regras, sem IA.
- Núcleo isolado da CLI para os testes em `tests/test_main.py` (12 testes).

## Limites conhecidos

Não entende sentido, concordância nem regência; lista de acentos limitada;
crase só em expressões fixas. Detalhes no README.
