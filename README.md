# Revisor de Textos

![Revisor de Textos](assets/banner.svg)

<p align="center"><img src="assets/logo.svg" alt="Logotipo Revisor de Textos" width="120"></p>

Revisor de português **baseado em regras**, feito só com a biblioteca padrão do Python 3. Ele aponta problemas comuns de escrita — espaçamento, pontuação, maiúsculas, palavras repetidas, acentos esquecidos, crase em expressões fixas e frases muito longas — com o **número da linha** de cada problema, e pode aplicar as correções seguras automaticamente.

> **Status:** MVP funcional testado em 2026-12-17 (12 testes automatizados passando). Honestidade: é um revisor por regras, **não é IA nem corretor gramatical completo** — ele não entende o sentido do texto (veja os limites abaixo).

## O que ele detecta

- Espaço duplo, espaço antes de pontuação e falta de espaço depois do ponto.
- Sinal de pontuação repetido e texto sem pontuação final.
- Frase começando com letra minúscula (início ou depois de `.`, `!`, `?`).
- Palavra repetida em seguida (`foi foi`).
- Acentos comuns esquecidos, de uma lista embutida com ~80 palavras (`voce` → `você`, `nao` → `não`, `programacao` → `programação`...).
- Expressões fixas com crase/forma certa (`as vezes` → `às vezes`, `derrepente` → `de repente`...).
- Frases muito longas (limite configurável) e estatísticas de legibilidade: palavras, frases, parágrafos e média de palavras por frase.
- Sugestões de formalidade (`pra`, `tá`, `né`) — só apontadas, nunca aplicadas sozinhas.

## Instalação

Não precisa instalar dependências — só Python 3.10+.

```bash
git clone https://github.com/AllisonGrativol/revisor-de-textos.git
cd revisor-de-textos
```

## Uso

Revisar um arquivo (só relatório):

```bash
python3 src/main.py examples/texto-com-erros.txt
```

Saída real desse comando (resumida):

```text
=== Relatório de revisão (por regras) ===
Palavras: 47 | Frases: 3 | Parágrafos: 1
Média de palavras por frase: 15.7 (frases de tamanho médio)

10 problema(s) encontrado(s):
  [linha 1] (pontuação) espaço antes de sinal de pontuação
  [linha 1] (repetição) palavra repetida: 'repetiu repetiu'
  [linha 1] (expressão) 'as vezes' -> 'às vezes'
  [linha 1] (acentuação) 'voce' -> 'você'
  ...
```

Aplicar as correções seguras e salvar em outro arquivo:

```bash
python3 src/main.py examples/texto-com-erros.txt --corrigir -o examples/texto-corrigido.txt
# Texto corrigido salvo em: examples/texto-corrigido.txt
```

Resultado em [`examples/texto-corrigido.txt`](examples/texto-corrigido.txt):

```text
Você já percebeu como a programação ajuda na escola? Às vezes a gente escreve um texto correndo e esquece de revisar. Depois percebe que repetiu palavras e que não colocou acento em várias delas.
```

Outras opções:

```bash
python3 src/main.py --texto "voce nao veio ." --corrigir   # texto direto no comando
python3 src/main.py texto.txt --limite-frase 20            # frase longa a partir de 20 palavras
python3 src/main.py --help
```

## Testes

```bash
python3 -m unittest discover -s tests -v
# Ran 12 tests ... OK
```

## Limites honestos

- **Não é IA e não entende o sentido**: não detecta concordância, regência, ambiguidade nem erro de lógica do texto.
- A lista de acentos é embutida e limitada (~80 palavras comuns); palavra fora da lista não é corrigida.
- Crase só é tratada em expressões fixas (`às vezes`, `à medida que`); casos que dependem do contexto ficam para a revisão humana.
- O `--corrigir` só aplica correções seguras e previsíveis; sugestões de estilo nunca são aplicadas sozinhas. Mesmo assim, **leia o resultado** antes de usar.
- Feito para português brasileiro; textos em outro idioma vão gerar apontamentos sem sentido.

## Estrutura

```text
.
├── assets/banner.svg
├── docs/architecture.md
├── examples/            # texto com erros + versão corrigida
├── src/main.py          # ferramenta completa (regras, relatório, CLI)
├── tests/test_main.py
├── .gitignore
├── LICENSE
├── PROMPT-MUSE.md
└── README.md
```

## Roadmap

- [x] Menor caso de uso funcional (relatório + correções seguras)
- [x] Núcleo com testes automatizados
- [x] Exemplo reproduzível de uso
- [ ] Ampliar a lista de acentos e expressões
- [ ] Relatório em JSON para usar em outros programas

## PROMPT PARA COLOCAR NO MUSE

Copie o texto abaixo e cole no Muse para ele instalar, implementar, testar e deixar esta ferramenta funcionando no seu computador:

```text
Muse, instale e deixe funcionando neste computador a ferramenta Revisor de Textos.

Repositório: https://github.com/AllisonGrativol/revisor-de-textos
O que ela é: Motor de revisão textual para deixar textos mais claros, naturais e adequados ao tom desejado.
Topics do projeto: python, nlp, writing, text-processing, ai, educacao

Faça tudo, nesta ordem, sem pular etapa:

1. ANALISE O REPOSITÓRIO INTEIRO antes de programar: README.md, docs/architecture.md, descrição, topics e estrutura de pastas. Entenda qual é a ferramenta, para quem ela serve e qual é o menor funcionamento real e útil dela. Se algo estiver ambíguo, escolha a opção mais simples e segura e me diga o que escolheu.

2. IMPLEMENTE O CÓDIGO COMPLETO E FUNCIONAL dentro de src/, certinho e organizado: ponto de entrada claro (ex.: src/main.py ou CLI equivalente), código limpo e comentado em português onde ajudar, mensagens de erro claras, sem senha/token/dado pessoal no código, e requirements.txt ou pyproject.toml quando houver dependências (prefira biblioteca padrão e ferramentas gratuitas). Nada de código de mentira, função vazia ou "TODO" no caminho principal.

3. CRIE TESTES em tests/ cobrindo o caminho principal e os erros mais comuns, e RODE os testes até todos passarem. Se um teste falhar, corrija o código, não o teste só para passar.

4. INSTALE A FERRAMENTA NESTE COMPUTADOR: baixe/clone o repositório, instale as dependências, configure o que for preciso e deixe um comando ou atalho pronto para eu usar. Peça minha confirmação antes de instalar algo fora da pasta do projeto ou que peça permissão de administrador, e não apague meus arquivos.

5. DOCUMENTE INSTALAÇÃO E USO passo a passo no README, em português brasileiro simples, com exemplos reais de comando (entrada e saída esperada), para qualquer pessoa saber utilizar a ferramenta certinho sem precisar adivinhar nada. Atualize o README somente com o que foi realmente implementado e testado — nunca apresente como pronto algo que não funciona.

6. ORGANIZE AS IMAGENS: mantenha o banner em assets/banner.svg referenciado no topo do README e, quando fizer sentido, adicione diagrama ou imagem de exemplo em assets/ explicando o fluxo da ferramenta. Deixe a estrutura profissional: README, PROMPT-MUSE.md, docs/architecture.md, LICENSE, .gitignore, src/, tests/ e assets/.

RESPONSABILIDADE: respeite direitos autorais, privacidade, consentimento das pessoas e os termos de uso dos serviços envolvidos. Não implemente nada para burlar proteções, coletar dados de terceiros sem consentimento ou usar a ferramenta de forma abusiva.

7. VERIFIQUE EXECUTANDO DE VERDADE: rode a ferramenta com um exemplo real, mostre a saída, rode os testes de novo e só considere pronto quando funcionar. No final, me entregue um resumo curto: o que a ferramenta faz, onde ficou instalada, o comando para usar, o que foi testado e passou, e como desinstalar se eu quiser.

Meta: sair de repositório só organizado para ferramenta nota 10 — funcionando, testada, documentada e bonita.

AUTONOMIA TOTAL (prompt único): este é um super prompt de ponta a ponta — eu mando uma vez só e você faz tudo lá dentro, sem eu precisar mandar vários comandos depois. Não pare no meio, não faça perguntas desnecessárias e decida sozinho todos os detalhes razoáveis (estrutura, nomes de arquivos, biblioteca gratuita, formato de saída). Só pare e me pergunte se houver bloqueio real de permissão/segurança ou uma decisão que só eu posso tomar. Se uma etapa falhar, tente outra forma segura antes de desistir, e continue até a ferramenta estar funcionando e testada.
```

## Licença

MIT. Consulte `LICENSE`.
