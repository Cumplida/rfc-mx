/** Un motivo por el que el RFC o la CURP no es válido. */
export interface ErrorDeValidacion {
  /** VACIO, CARACTERES, LONGITUD, ESTRUCTURA, FECHA, HOMOCLAVE o DIGITO_VERIFICADOR. */
  codigo: 'VACIO' | 'CARACTERES' | 'LONGITUD' | 'ESTRUCTURA' | 'FECHA' | 'HOMOCLAVE' | 'DIGITO_VERIFICADOR';
  /** Explicación en español llano. */
  mensaje: string;
}

export type TipoRfc = 'fisica' | 'moral' | 'generico_nacional' | 'generico_extranjero';

export interface ResultadoRfc {
  /** Lo que se recibió, sin tocar. */
  entrada: string;
  /** El RFC normalizado (mayúsculas, sin espacios, guiones ni puntos). */
  rfc: string;
  valido: boolean;
  tipo: TipoRfc | null;
  errores: ErrorDeValidacion[];
  /** Observaciones que no invalidan el RFC. */
  advertencias: string[];
  /** La fecha del RFC (AAMMDD separada), si se pudo leer. El siglo no viene en el RFC. */
  fecha: { anio: string; mes: string; dia: string } | null;
  /** El dígito verificador que corresponde a los demás caracteres, si se pudo calcular. */
  digitoEsperado: string | null;
}

export interface ResultadoCurp {
  entrada: string;
  curp: string;
  valido: boolean;
  errores: ErrorDeValidacion[];
  advertencias: string[];
  /** AAAA-MM-DD; el siglo sale de la posición 17 (número: 1900–1999; letra: 2000 en adelante). */
  fechaDeNacimiento: string | null;
  sexo: 'H' | 'M' | 'X' | null;
  entidad: string | null;
  digitoEsperado: string | null;
}

export interface OpcionesCurp {
  /** AAAA-MM-DD contra la que se revisa que la fecha de nacimiento no sea futura. Por omisión, hoy. */
  hoy?: string;
}

export type Resultado = ({ clase: 'rfc' } & ResultadoRfc) | ({ clase: 'curp' } & ResultadoCurp);

export declare const RFC_GENERICOS: Readonly<Record<'XAXX010101000' | 'XEXX010101000', { tipo: TipoRfc; descripcion: string }>>;
export declare const ENTIDADES_CURP: Readonly<Record<string, string>>;

/** Quita espacios, guiones y puntos, y pasa a mayúsculas. */
export declare function normalizar(texto: unknown): string;
/** Dígito verificador del RFC (módulo 11) de los 11 (moral) o 12 (física) primeros caracteres. */
export declare function digitoVerificadorRfc(base: string): string;
/** Dígito verificador de la CURP (módulo 10) de los 17 primeros caracteres. */
export declare function digitoVerificadorCurp(base: string): string;
export declare function validarRfc(texto: string): ResultadoRfc;
export declare function validarCurp(texto: string, opciones?: OpcionesCurp): ResultadoCurp;
/** Si tiene 18 caracteres lo trata como CURP; si no, como RFC. */
export declare function validar(texto: string, opciones?: OpcionesCurp): Resultado;
/** Un RFC o CURP por renglón (o separados por coma, punto y coma o tabulador), o un arreglo. */
export declare function validarLista(lista: string | string[], opciones?: OpcionesCurp): Resultado[];
