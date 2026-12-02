import json
import pathlib
import subprocess
import sys
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))

from rfc_mx import (  # noqa: E402
    digito_verificador_curp,
    digito_verificador_rfc,
    validar_curp,
    validar_lista,
    validar_rfc,
)

CASOS = json.loads((AQUI.parent.parent / "casos.json").read_text(encoding="utf-8"))


class Comun:
    def revisar(self, r, c):
        self.assertEqual(r["valido"], c["valido"], "valido")
        self.assertEqual([e["codigo"] for e in r["errores"]], c["errores"], "códigos de error")
        if "digito_esperado" in c:
            self.assertEqual(r["digito_esperado"], c["digito_esperado"])
        if "mensaje" in c:
            self.assertEqual(r["errores"][0]["mensaje"], c["mensaje"])
        if "advertencia_contiene" in c:
            self.assertTrue(any(c["advertencia_contiene"] in a for a in r["advertencias"]))
        for e in r["errores"]:
            self.assertGreater(len(e["mensaje"]), 20)


class PruebasRfc(unittest.TestCase, Comun):
    def test_casos(self):
        for c in CASOS["rfc"]:
            with self.subTest(c["nombre"]):
                r = validar_rfc(c["entrada"])
                self.revisar(r, c)
                self.assertEqual(r["tipo"], c["tipo"])
                if "rfc" in c:
                    self.assertEqual(r["rfc"], c["rfc"])


class PruebasCurp(unittest.TestCase, Comun):
    def test_casos(self):
        for c in CASOS["curp"]:
            with self.subTest(c["nombre"]):
                r = validar_curp(c["entrada"], hoy=CASOS["hoy"])
                self.revisar(r, c)
                for clave in ("fecha_de_nacimiento", "sexo", "entidad"):
                    if clave in c:
                        self.assertEqual(r[clave], c[clave], clave)


class PruebasVarias(unittest.TestCase):
    def test_lista(self):
        rs = validar_lista(CASOS["lista"]["entrada"], hoy=CASOS["hoy"])
        self.assertEqual([r["clase"] for r in rs], CASOS["lista"]["clases"])
        self.assertEqual([r["valido"] for r in rs], CASOS["lista"]["validos"])

    def test_digitos(self):
        self.assertEqual(digito_verificador_rfc("ZZZ991231AB"), "2")
        self.assertEqual(digito_verificador_curp("ZAZZ800101HNEZZZ0"), "1")
        with self.assertRaises(ValueError):
            digito_verificador_rfc("ABC")

    def test_linea_de_comandos(self):
        entorno = {"PYTHONPATH": str(AQUI.parent / "src"), "PYTHONIOENCODING": "utf-8"}
        ok = subprocess.run([sys.executable, "-m", "rfc_mx", "validar", "XAXX010101000", "--csv"],
                            capture_output=True, text=True, env=entorno, encoding="utf-8")
        self.assertEqual(ok.returncode, 0)
        self.assertTrue(ok.stdout.startswith("entrada,clase,valido,tipo,motivo"))
        self.assertIn("XAXX010101000,rfc,si,generico_nacional,", ok.stdout)
        malo = subprocess.run([sys.executable, "-m", "rfc_mx", "VALIDAR", "ZZZ991231AB3"],
                              capture_output=True, text=True, env=entorno, encoding="utf-8")
        self.assertEqual(malo.returncode, 1)


if __name__ == "__main__":
    unittest.main()
