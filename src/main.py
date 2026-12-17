#!/usr/bin/env python3
"""Revisor de Textos: revisão de português baseada em regras (sem IA).

Aponta problemas comuns — espaçamento, pontuação, maiúsculas, palavras
repetidas, acentos de uma lista embutida, frases muito longas — e, com
--corrigir, aplica apenas as correções seguras. É um revisor por regras:
não entende o sentido do texto e não substitui a revisão humana.

Somente biblioteca padrão do Python 3.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# Palavras comuns escritas sem acento -> forma correta (correção segura).
ACENTOS = {
    "voce": "você", "voces": "vocês", "nao": "não", "tambem": "também",
    "ja": "já", "so": "só", "ate": "até", "apos": "após", "atraves": "através",
    "entao": "então", "porque": "porque", "saude": "saúde", "familia": "família",
    "historia": "história", "memoria": "memória", "vitoria": "vitória",
    "importancia": "importância", "experiencia": "experiência",
    "educacao": "educação", "informacao": "informação", "situacao": "situação",
    "organizacao": "organização", "programacao": "programação",
    "computacao": "computação", "portugues": "português", "ingles": "inglês",
    "facil": "fácil", "dificil": "difícil", "util": "útil", "possivel": "possível",
    "necessario": "necessário", "numero": "número", "pagina": "página",
    "codigo": "código", "publico": "público", "unico": "único",
    "proximo": "próximo", "ultimo": "último", "otimo": "ótimo",
    "area": "área", "ideia": "ideia", "conteudo": "conteúdo",
    "inicio": "início", "exercicio": "exercício", "servico": "serviço",
    "preco": "preço", "endereco": "endereço", "comeco": "começo",
    "cabeca": "cabeça", "crianca": "criança", "esperanca": "esperança",
    "licao": "lição", "atencao": "atenção", "solucao": "solução",
    "funcao": "função", "questao": "questão", "razao": "razão",
    "coracao": "coração", "mao": "mão", "irmao": "irmão", "pao": "pão",
    "onibus": "ônibus", "arvore": "árvore", "musica": "música",
    "logica": "lógica", "varias": "várias", "varios": "vários", "pratica": "prática", "tecnica": "técnica",
    "matematica": "matemática", "gramatica": "gramática",
}
# Expressões com crase/forma fixa frequentemente erradas.
EXPRESSOES = {
    "as vezes": "às vezes", "a medida que": "à medida que",
    "derrepente": "de repente", "concerteza": "com certeza",
    "porisso": "por isso", "apartir": "a partir", "emcima": "em cima",
}
# Sugestões apenas (não aplicadas no --corrigir, pois dependem do contexto).
SUGESTOES = {
    "pra": "para (em texto formal)", "tá": "está (em texto formal)",
    "né": "não é (em texto formal)", "tipo assim": "evite o vício de linguagem",
}


@dataclass
class Problema:
    linha: int
    tipo: str
    mensagem: str


def _preservar_caixa(original: str, correcao: str) -> str:
    if original.isupper():
        return correcao.upper()
    if original[:1].isupper():
        return correcao[:1].upper() + correcao[1:]
    return correcao


def revisar(texto: str, limite_frase: int = 30) -> list[Problema]:
    """Retorna a lista de problemas encontrados, com número da linha."""
    problemas: list[Problema] = []
    for numero, linha in enumerate(texto.splitlines(), 1):
        if "  " in linha:
            problemas.append(Problema(numero, "espaçamento",
                                      "espaço duplo (use um espaço só)"))
        if re.search(r"\s[.,;:!?]", linha):
            problemas.append(Problema(numero, "pontuação",
                                      "espaço antes de sinal de pontuação"))
        if re.search(r"[.,;:!?][A-Za-zÀ-ÿ]", linha):
            problemas.append(Problema(numero, "pontuação",
                                      "falta espaço depois do sinal de pontuação"))
        if re.search(r"([.,;:!?])\1+", linha):
            problemas.append(Problema(numero, "pontuação",
                                      "sinal de pontuação repetido"))
        for m in re.finditer(r"\b(\w+)\s+\1\b", linha, flags=re.IGNORECASE):
            problemas.append(Problema(numero, "repetição",
                                      f"palavra repetida: '{m.group(1)} {m.group(1)}'"))
        for m in re.finditer(r"(?:^|[.!?]\s+)([a-zà-ÿ])", linha):
            problemas.append(Problema(numero, "maiúscula",
                                      "frase começando com letra minúscula"))
        minuscula = linha.lower()
        for errada, certa in EXPRESSOES.items():
            if errada != certa and re.search(rf"\b{re.escape(errada)}\b", minuscula):
                problemas.append(Problema(numero, "expressão",
                                          f"'{errada}' -> '{certa}'"))
        for m in re.finditer(r"[A-Za-zÀ-ÿ]+", linha):
            palavra = m.group(0)
            chave = palavra.lower()
            if chave in ACENTOS and ACENTOS[chave] != chave:
                problemas.append(Problema(
                    numero, "acentuação",
                    f"'{palavra}' -> '{_preservar_caixa(palavra, ACENTOS[chave])}'"))
            elif chave in SUGESTOES:
                problemas.append(Problema(numero, "sugestão",
                                          f"'{palavra}': considere {SUGESTOES[chave]}"))
    # frases muito longas + pontuação final (sobre o texto inteiro)
    frases = [f.strip() for f in re.split(r"(?<=[.!?])\s+", texto.replace("\n", " "))
              if f.strip()]
    for frase in frases:
        palavras = len(frase.split())
        if palavras > limite_frase:
            problemas.append(Problema(0, "legibilidade",
                                      f"frase muito longa ({palavras} palavras): "
                                      f"'{frase[:60]}...' — considere dividir"))
    if texto.strip() and texto.strip()[-1] not in ".!?…\"'”":
        problemas.append(Problema(len(texto.splitlines()), "pontuação",
                                  "texto sem pontuação final"))
    return problemas


def corrigir(texto: str) -> str:
    """Aplica somente correções seguras e previsíveis."""
    resultado = texto
    for errada, certa in EXPRESSOES.items():
        if errada != certa:
            resultado = re.sub(rf"\b{re.escape(errada)}\b",
                               lambda m: _preservar_caixa(m.group(0), certa),
                               resultado, flags=re.IGNORECASE)
    def trocar_acento(m: re.Match) -> str:
        palavra = m.group(0)
        certa = ACENTOS.get(palavra.lower())
        return _preservar_caixa(palavra, certa) if certa else palavra
    resultado = re.sub(r"[A-Za-zÀ-ÿ]+", trocar_acento, resultado)
    resultado = re.sub(r"\b(\w+)(\s+)\1\b", r"\1", resultado, flags=re.IGNORECASE)
    resultado = re.sub(r"[ \t]{2,}", " ", resultado)
    resultado = re.sub(r"\s+([.,;:!?])", r"\1", resultado)
    resultado = re.sub(r"([.,;:!?])([A-Za-zÀ-ÿ])", r"\1 \2", resultado)
    resultado = re.sub(r"([.!?])\1+", r"\1", resultado)
    # maiúscula no início de cada frase/linha
    resultado = re.sub(r"(^|[.!?]\s+|\n\s*)([a-zà-ÿ])",
                       lambda m: m.group(1) + m.group(2).upper(), resultado)
    return resultado


def estatisticas(texto: str) -> dict:
    palavras = re.findall(r"[A-Za-zÀ-ÿ0-9]+", texto)
    frases = [f for f in re.split(r"(?<=[.!?])\s+", texto.replace("\n", " "))
              if f.strip()]
    paragrafos = [p for p in texto.split("\n\n") if p.strip()]
    media = round(len(palavras) / len(frases), 1) if frases else 0.0
    if media == 0:
        nivel = "sem frases"
    elif media <= 15:
        nivel = "frases curtas, leitura fácil"
    elif media <= 22:
        nivel = "frases de tamanho médio"
    else:
        nivel = "frases longas, leitura mais difícil"
    return {"palavras": len(palavras), "frases": len(frases),
            "paragrafos": len(paragrafos), "media_palavras_frase": media,
            "legibilidade": nivel, "caracteres": len(texto)}


def relatorio(texto: str, limite_frase: int = 30) -> str:
    problemas = revisar(texto, limite_frase)
    stats = estatisticas(texto)
    linhas = ["=== Relatório de revisão (por regras) ===",
              f"Palavras: {stats['palavras']} | Frases: {stats['frases']} | "
              f"Parágrafos: {stats['paragrafos']}",
              f"Média de palavras por frase: {stats['media_palavras_frase']} "
              f"({stats['legibilidade']})", ""]
    if not problemas:
        linhas.append("Nenhum problema encontrado pelas regras.")
    else:
        linhas.append(f"{len(problemas)} problema(s) encontrado(s):")
        for p in problemas:
            onde = f"linha {p.linha}" if p.linha else "texto"
            linhas.append(f"  [{onde}] ({p.tipo}) {p.mensagem}")
    linhas.append("")
    linhas.append("Observação: revisor baseado em regras, sem IA. "
                  "Ele não entende o sentido nem cobre toda a gramática.")
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="revisor-de-textos",
        description="Revisa textos em português com regras simples: espaçamento, "
                    "pontuação, maiúsculas, repetições, acentos comuns e "
                    "legibilidade. Não é IA nem corretor gramatical completo.")
    parser.add_argument("arquivo", nargs="?", help="arquivo .txt para revisar")
    parser.add_argument("--texto", help="texto direto na linha de comando")
    parser.add_argument("--corrigir", action="store_true",
                        help="aplica as correções seguras (além do relatório)")
    parser.add_argument("-o", "--saida",
                        help="arquivo para salvar o texto corrigido "
                             "(padrão: imprime na tela)")
    parser.add_argument("--limite-frase", type=int, default=30,
                        help="palavras acima das quais a frase é longa (padrão: 30)")
    args = parser.parse_args(argv)

    try:
        if args.texto is not None:
            texto = args.texto
        elif args.arquivo:
            texto = Path(args.arquivo).read_text(encoding="utf-8")
        else:
            parser.error("informe um arquivo ou use --texto")
    except OSError as erro:
        print(f"Erro: não consegui ler a entrada: {erro}", file=sys.stderr)
        return 1
    if not texto.strip():
        print("Erro: o texto está vazio.", file=sys.stderr)
        return 1

    print(relatorio(texto, args.limite_frase))
    if args.corrigir:
        corrigido = corrigir(texto)
        if args.saida:
            Path(args.saida).write_text(corrigido, encoding="utf-8")
            print(f"\nTexto corrigido salvo em: {args.saida}")
        else:
            print("\n=== Texto corrigido (correções seguras) ===\n" + corrigido)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
