import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import main  # noqa: E402


def tipos(texto):
    return {p.tipo for p in main.revisar(texto)}


class TestRevisar(unittest.TestCase):
    def test_espaco_duplo_e_antes_de_pontuacao(self):
        self.assertIn("espaçamento", tipos("Olá  mundo ."))
        self.assertIn("pontuação", tipos("Olá  mundo ."))

    def test_falta_espaco_depois_do_ponto(self):
        self.assertIn("pontuação", tipos("Acabou.Começou de novo."))

    def test_palavra_repetida(self):
        problemas = main.revisar("Ele foi foi embora.")
        self.assertTrue(any(p.tipo == "repetição" for p in problemas))

    def test_minuscula_apos_ponto(self):
        self.assertIn("maiúscula", tipos("Chegou. depois saiu."))

    def test_acento_comum_e_crase(self):
        problemas = main.revisar("Voce nao veio as vezes.")
        mensagens = " ".join(p.mensagem for p in problemas)
        self.assertIn("Você", mensagens)
        self.assertIn("não", mensagens)
        self.assertIn("às vezes", mensagens)

    def test_frase_longa_e_legibilidade(self):
        texto = " ".join(["palavra"] * 40) + "."
        self.assertIn("legibilidade", tipos(texto))

    def test_texto_correto_sem_problemas(self):
        self.assertEqual(main.revisar("O texto está correto. Tudo certo!"), [])

    def test_numero_da_linha(self):
        problemas = main.revisar("Tudo certo.\nlinha  com erro.")
        self.assertTrue(any(p.linha == 2 for p in problemas))


class TestCorrigir(unittest.TestCase):
    def test_correcoes_seguras(self):
        saida = main.corrigir("voce  nao veio .depois foi foi embora")
        self.assertEqual(saida, "Você não veio. Depois foi embora")

    def test_preserva_caixa_alta(self):
        self.assertIn("NÃO", main.corrigir("NAO sei."))

    def test_nao_inventa_correcao(self):
        texto = "O texto está correto."
        self.assertEqual(main.corrigir(texto), texto)


class TestEstatisticas(unittest.TestCase):
    def test_contagens(self):
        stats = main.estatisticas("Um dois três. Quatro cinco.")
        self.assertEqual(stats["palavras"], 5)
        self.assertEqual(stats["frases"], 2)
        self.assertEqual(stats["media_palavras_frase"], 2.5)


if __name__ == "__main__":
    unittest.main()
