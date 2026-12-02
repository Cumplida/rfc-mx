"""rfc-mx: validación de RFC y CURP de México, sin dependencias.

Licencia MIT. https://github.com/Cumplida/rfc-mx
"""

from __future__ import annotations

import datetime as _dt
import re as _re
from typing import Any, Dict, Iterable, List, Optional, Union

__version__ = "0.1.0"

__all__ = [
    "RFC_GENERICOS",
    "ENTIDADES_CURP",
    "normalizar",
    "digito_verificador_rfc",
    "digito_verificador_curp",
    "validar_rfc",
    "validar_curp",
    "validar",
    "validar_lista",
]

_DICCIONARIO_RFC = "0123456789ABCDEFGHIJKLMN&OPQRSTUVWXYZ Ñ"
_DICCIONARIO_CURP = "0123456789ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"

RFC_GENERICOS = {
    "XAXX010101000": {
        "tipo": "generico_nacional",
        "descripcion": "RFC genérico nacional: operaciones con el público en general (receptor sin RFC).",
    },
    "XEXX010101000": {
        "tipo": "generico_extranjero",
        "descripcion": "RFC genérico extranjero: residentes en el extranjero sin RFC mexicano.",
    },
}

_PALABRAS_INCONVENIENTES_RFC = frozenset(
    (
        "BUEI BUEY CACA CACO CAGA CAGO CAKA CAKO COGE COJA COJE COJI COJO CULO FETO GUEY JOTO "
        "KACA KACO KAGA KAGO KOGE KOJO KAKA KULO MAME MAMO MEAR MEAS MEON MION MOCO MULA PEDA "
        "PEDO PENE PUTA PUTO QULO RATA RUIN"
    ).split()
)

_PALABRAS_INCONVENIENTES_CURP = frozenset(
    (
        "BACA BAKA BUEI BUEY CACA CACO CAGA CAGO CAKA CAKO COGE COGI COJA COJE COJI COJO COLA "
        "CULO FALO FETO GETA GUEI GUEY JETA JOTO KACA KACO KAGA KAGO KAKA KAKO KOGE KOGI KOJA "
        "KOJE KOJI KOJO KOLA KULO LILO LOCA LOCO LOKA LOKO MAME MAMO MEAR MEAS MEON MIAR MION "
        "MOCO MOKO MULA MULO NACA NACO PEDA PEDO PENE PIPI PITO POPO PUTA PUTO QULO RATA ROBA "
        "ROBE ROBO RUIN SENO TETA VACA VAGA VAGO VAKA VUEI VUEY WUEI WUEY"
    ).split()
)

ENTIDADES_CURP = {
    "AS": "Aguascalientes", "BC": "Baja California", "BS": "Baja California Sur", "CC": "Campeche",
    "CL": "Coahuila", "CM": "Colima", "CS": "Chiapas", "CH": "Chihuahua", "DF": "Ciudad de México",
    "DG": "Durango", "GT": "Guanajuato", "GR": "Guerrero", "HG": "Hidalgo", "JC": "Jalisco",
    "MC": "Estado de México", "MN": "Michoacán", "MS": "Morelos", "NT": "Nayarit", "NL": "Nuevo León",
    "OC": "Oaxaca", "PL": "Puebla", "QT": "Querétaro", "QR": "Quintana Roo", "SP": "San Luis Potosí",
    "SL": "Sinaloa", "SR": "Sonora", "TC": "Tabasco", "TS": "Tamaulipas", "TL": "Tlaxcala",
    "VZ": "Veracruz", "YN": "Yucatán", "ZS": "Zacatecas", "NE": "Nacido en el extranjero",
}

_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
          "septiembre", "octubre", "noviembre", "diciembre"]


def normalizar(texto: Any) -> str:
    """Quita espacios, guiones y puntos, y pasa a mayúsculas."""
    if texto is None:
        return ""
    return _re.sub(r"[\s\-.]", "", str(texto).upper())


def _bisiesto(anio: int) -> bool:
    return (anio % 4 == 0 and anio % 100 != 0) or anio % 400 == 0


def _dias_del_mes(anio: int, mes: int) -> int:
    return [31, 29 if _bisiesto(anio) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mes - 1]


def _motivo_de_fecha(aammdd: str, siglos: Iterable[int]) -> Optional[str]:
    aa, mm, dd = int(aammdd[0:2]), int(aammdd[2:4]), int(aammdd[4:6])
    if mm < 1 or mm > 12:
        return f"El mes «{aammdd[2:4]}» no existe (debe ir de 01 a 12)."
    if dd < 1:
        return f"El día «{aammdd[4:6]}» no existe."
    if not any(dd <= _dias_del_mes(s + aa, mm) for s in siglos):
        if mm == 2 and dd == 29:
            return f"El 29 de febrero del año «{aammdd[0:2]}» no existe: ese año no fue bisiesto."
        return f"El {dd} de {_MESES[mm - 1]} no existe."
    return None


def _valor(diccionario: str, caracter: str) -> int:
    v = diccionario.find(caracter)
    if v < 0:
        raise ValueError(f"Carácter fuera del diccionario: {caracter}")
    return v


def digito_verificador_rfc(base: str) -> str:
    """Dígito verificador del RFC (módulo 11) de los 11 (moral) o 12 (física) primeros caracteres."""
    b = normalizar(base)
    if len(b) not in (11, 12):
        raise ValueError("La base del RFC debe tener 11 (moral) o 12 (física) caracteres.")
    doce = " " + b if len(b) == 11 else b
    suma = sum(_valor(_DICCIONARIO_RFC, c) * (13 - i) for i, c in enumerate(doce))
    residuo = suma % 11
    if residuo == 0:
        return "0"
    d = 11 - residuo
    return "A" if d == 10 else str(d)


def digito_verificador_curp(base: str) -> str:
    """Dígito verificador de la CURP (módulo 10) de los 17 primeros caracteres."""
    b = normalizar(base)
    if len(b) != 17:
        raise ValueError("La base de la CURP debe tener 17 caracteres.")
    suma = sum(_valor(_DICCIONARIO_CURP, c) * (18 - i) for i, c in enumerate(b))
    return str((10 - suma % 10) % 10)


def _error(codigo: str, mensaje: str) -> Dict[str, str]:
    return {"codigo": codigo, "mensaje": mensaje}


def _posiciones_invalidas(texto: str, patron: str) -> List[str]:
    return [f"«{c}» (posición {i + 1})" for i, c in enumerate(texto) if not _re.fullmatch(patron, c)]


def validar_rfc(texto: Any) -> Dict[str, Any]:
    """Valida un RFC de persona física (13), moral (12) o uno de los genéricos."""
    original = "" if texto is None else str(texto)
    rfc = normalizar(original)
    r: Dict[str, Any] = {
        "entrada": original, "rfc": rfc, "valido": False, "tipo": None,
        "errores": [], "advertencias": [], "fecha": None, "digito_esperado": None,
    }
    if rfc != original.strip() and rfc:
        r["advertencias"].append("Se quitaron espacios, guiones o puntos, o se pasaron letras a mayúsculas.")
    if not rfc:
        r["errores"].append(_error("VACIO", "No se escribió ningún RFC."))
        return r
    malas = _posiciones_invalidas(rfc, r"[A-Z0-9Ñ&]")
    if malas:
        r["errores"].append(_error("CARACTERES", f"Tiene caracteres que un RFC no usa: {', '.join(malas)}. Sólo van letras, números, Ñ y &."))
        return r
    if len(rfc) not in (12, 13):
        r["errores"].append(_error("LONGITUD", f"Tiene {len(rfc)} caracteres. El de una persona moral tiene 12 y el de una persona física, 13."))
        return r
    if rfc in RFC_GENERICOS:
        r["valido"] = True
        r["tipo"] = RFC_GENERICOS[rfc]["tipo"]
        r["advertencias"].append(RFC_GENERICOS[rfc]["descripcion"])
        r["fecha"] = {"anio": "01", "mes": "01", "dia": "01"}
        r["digito_esperado"] = "0"
        return r
    fisica = len(rfc) == 13
    n = 4 if fisica else 3
    letras, fecha, homoclave = rfc[:n], rfc[n:n + 6], rfc[n + 6:]
    r["tipo"] = "fisica" if fisica else "moral"

    malas_letras = _posiciones_invalidas(letras, r"[A-ZÑ&]")
    if malas_letras:
        quien = "nombre" if fisica else "nombre o razón social"
        r["errores"].append(_error("ESTRUCTURA", f"Las primeras {n} posiciones deben ser letras (las iniciales del {quien}); hay {', '.join(malas_letras)}."))
    if not _re.fullmatch(r"[0-9]{6}", fecha):
        r["errores"].append(_error("ESTRUCTURA", f"Las posiciones {n + 1} a {n + 6} deben ser seis números con la fecha (AAMMDD); dice «{fecha}»."))
    else:
        motivo = _motivo_de_fecha(fecha, (1900, 2000))
        if motivo:
            que = "de nacimiento" if fisica else "de constitución"
            r["errores"].append(_error("FECHA", f"La fecha {que} no es válida. {motivo}"))
        r["fecha"] = {"anio": fecha[0:2], "mes": fecha[2:4], "dia": fecha[4:6]}
    if not _re.fullmatch(r"[A-Z0-9]{2}[0-9A]", homoclave):
        malas_hc = _posiciones_invalidas(homoclave[:2], r"[A-Z0-9]")
        if malas_hc:
            r["errores"].append(_error("HOMOCLAVE", f"La homoclave (las dos posiciones antes de la última) sólo lleva letras sin Ñ ni & y números; hay {', '.join(malas_hc)}."))
        if not _re.fullmatch(r"[0-9A]", homoclave[2]):
            r["errores"].append(_error("DIGITO_VERIFICADOR", f"El último carácter es el dígito verificador y sólo puede ser un número o «A»; dice «{homoclave[2]}»."))
    if not r["errores"]:
        esperado = digito_verificador_rfc(rfc[:-1])
        r["digito_esperado"] = esperado
        if esperado != rfc[-1]:
            r["errores"].append(_error("DIGITO_VERIFICADOR", f"El dígito verificador no coincide: con los primeros {len(rfc) - 1} caracteres debería ser «{esperado}» y dice «{rfc[-1]}». Casi siempre es un error de captura en alguna posición."))
    if _re.search(r"[0O]", homoclave[:2]):
        r["advertencias"].append("La homoclave tiene un «0» o una «O», que la tabla de homoclaves del SAT no usa. Revise que no se haya confundido una con otra.")
    if fisica and letras in _PALABRAS_INCONVENIENTES_RFC:
        r["advertencias"].append(f"Las letras «{letras}» forman una palabra que el SAT no asigna (cambia la última letra por X). Revise la captura.")
    r["valido"] = not r["errores"]
    return r


def validar_curp(texto: Any, hoy: Optional[str] = None) -> Dict[str, Any]:
    """Valida una CURP (18 caracteres). ``hoy`` (AAAA-MM-DD) sirve para revisar fechas futuras."""
    original = "" if texto is None else str(texto)
    curp = normalizar(original)
    r: Dict[str, Any] = {
        "entrada": original, "curp": curp, "valido": False, "errores": [], "advertencias": [],
        "fecha_de_nacimiento": None, "sexo": None, "entidad": None, "digito_esperado": None,
    }
    if curp != original.strip() and curp:
        r["advertencias"].append("Se quitaron espacios, guiones o puntos, o se pasaron letras a mayúsculas.")
    if not curp:
        r["errores"].append(_error("VACIO", "No se escribió ninguna CURP."))
        return r
    malas = _posiciones_invalidas(curp, r"[A-Z0-9]")
    if malas:
        r["errores"].append(_error("CARACTERES", f"Tiene caracteres que una CURP no usa: {', '.join(malas)}. Sólo van letras sin Ñ (se escribe X) y números."))
        return r
    if len(curp) != 18:
        r["errores"].append(_error("LONGITUD", f"Tiene {len(curp)} caracteres; una CURP tiene 18."))
        return r

    def est(cond: bool, msg: str) -> None:
        if not cond:
            r["errores"].append(_error("ESTRUCTURA", msg))

    est(bool(_re.fullmatch(r"[A-Z]", curp[0])), f"La posición 1 debe ser una letra (inicial del primer apellido); dice «{curp[0]}».")
    est(bool(_re.fullmatch(r"[AEIOUX]", curp[1])), f"La posición 2 debe ser una vocal o X (primera vocal interna del primer apellido); dice «{curp[1]}».")
    est(bool(_re.fullmatch(r"[A-Z]{2}", curp[2:4])), f"Las posiciones 3 y 4 deben ser letras; dicen «{curp[2:4]}».")
    fecha = curp[4:10]
    fecha_es_numero = bool(_re.fullmatch(r"[0-9]{6}", fecha))
    est(fecha_es_numero, f"Las posiciones 5 a 10 deben ser seis números con la fecha de nacimiento (AAMMDD); dicen «{fecha}».")
    sexo = curp[10]
    est(sexo in "HMX", f"La posición 11 es el sexo: H (hombre), M (mujer) o X; dice «{sexo}».")
    entidad = curp[11:13]
    est(entidad in ENTIDADES_CURP, f"Las posiciones 12 y 13 deben ser la clave de una entidad federativa (por ejemplo DF, JC, NL) o NE si nació en el extranjero; dicen «{entidad}».")
    est(bool(_re.fullmatch(r"[B-DF-HJ-NP-TV-Z]{3}", curp[13:16])), f"Las posiciones 14 a 16 deben ser consonantes (las internas de apellidos y nombre); dicen «{curp[13:16]}».")
    diferenciador = curp[16]
    est(bool(_re.fullmatch(r"[0-9A-Z]", diferenciador)), f"La posición 17 debe ser un número o una letra; dice «{diferenciador}».")
    est(curp[17].isdigit(), f"La posición 18 es el dígito verificador y debe ser un número; dice «{curp[17]}».")

    if fecha_es_numero:
        siglo = 1900 if diferenciador.isdigit() else 2000
        motivo = _motivo_de_fecha(fecha, (siglo,))
        if motivo:
            r["errores"].append(_error("FECHA", f"La fecha de nacimiento no es válida. {motivo}"))
        else:
            iso = f"{siglo + int(fecha[0:2])}-{fecha[2:4]}-{fecha[4:6]}"
            hoy_iso = hoy or _dt.date.today().isoformat()
            if iso > hoy_iso:
                r["errores"].append(_error("FECHA", f"La fecha de nacimiento ({iso}) es posterior a hoy. La posición 17 indica el siglo: un número para nacidos antes de 2000 y una letra para nacidos desde 2000."))
            else:
                r["fecha_de_nacimiento"] = iso
    if sexo in ("H", "M"):
        r["sexo"] = sexo
    if sexo == "X":
        r["sexo"] = "X"
        r["advertencias"].append("El sexo «X» es poco común en la CURP; verifique contra el documento.")
    if entidad in ENTIDADES_CURP:
        r["entidad"] = ENTIDADES_CURP[entidad]
    if not r["errores"]:
        esperado = digito_verificador_curp(curp[:17])
        r["digito_esperado"] = esperado
        if esperado != curp[17]:
            r["errores"].append(_error("DIGITO_VERIFICADOR", f"El dígito verificador no coincide: con los primeros 17 caracteres debería ser «{esperado}» y dice «{curp[17]}». Casi siempre es un error de captura en alguna posición."))
    if curp[:4] in _PALABRAS_INCONVENIENTES_CURP:
        r["advertencias"].append(f"Las letras «{curp[:4]}» forman una palabra que RENAPO no asigna (cambia la segunda letra por X). Revise la captura.")
    r["valido"] = not r["errores"]
    return r


def validar(texto: Any, hoy: Optional[str] = None) -> Dict[str, Any]:
    """Decide si el texto parece CURP (18 caracteres) o RFC, y lo valida."""
    if len(normalizar(texto)) == 18:
        return {"clase": "curp", **validar_curp(texto, hoy=hoy)}
    return {"clase": "rfc", **validar_rfc(texto)}


def validar_lista(lista: Union[str, Iterable[str]], hoy: Optional[str] = None) -> List[Dict[str, Any]]:
    """Valida una lista: texto con un RFC o CURP por renglón (o separados por coma, punto y coma o tabulador), o un iterable."""
    renglones = _re.split(r"\r?\n|[,;\t]", lista) if isinstance(lista, str) else list(lista)
    return [validar(x.strip(), hoy=hoy) for x in (str(x) for x in renglones) if x.strip()]
