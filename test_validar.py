import unittest

from test_resumo_privado import DATA, cli


class ValidarTest(unittest.TestCase):
    def test_valida_entrada_sem_expor_o_relatorio(self):
        result = cli("--validar", "--estrito")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_valida_tambem_limite_dos_links_sem_revelar_dados(self):
        data = {
            **DATA, "origem": "á" * 300, "destino": "é" * 300,
            "alternativas": [{"nome": "Nome sintético", "paradas": ["ó" * 300]}],
        }
        result = cli("--validar", data=data)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Revise o JSON", result.stderr)
        self.assertNotIn("sintético", result.stderr)

    def test_rejeita_opcoes_de_relatorio(self):
        for options in (("--csv",), ("--resumo",), ("--resumo-csv",),
                        ("--modo", "bicicleta"), ("--max-paradas", "0")):
            with self.subTest(options=options):
                result = cli("--validar", *options)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
