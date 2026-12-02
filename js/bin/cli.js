#!/usr/bin/env node
// rfc-mx — línea de comandos. Uso: rfc-mx validar <RFC o CURP...> [--csv|--json] [--archivo lista.txt]
import { readFileSync } from 'node:fs';
import { validar, validarLista } from '../src/index.js';

const AYUDA = `rfc-mx — valida RFC y CURP de México y dice por qué no son válidos.

Uso:
  rfc-mx validar <RFC o CURP> [más...]       valida uno o varios
  rfc-mx validar --archivo lista.txt         uno por renglón (también separados por coma)
  cat lista.txt | rfc-mx validar -           desde la entrada estándar

Opciones:
  --csv     salida en CSV (entrada,clase,valido,tipo,motivo)
  --json    salida en JSON
  --ayuda   esta ayuda

Código de salida: 0 si todos son válidos, 1 si alguno no lo es, 2 si el uso es incorrecto.
Nada sale de su computadora.`;

const NOMBRES = {
  fisica: 'de persona física',
  moral: 'de persona moral',
  generico_nacional: 'genérico nacional',
  generico_extranjero: 'genérico extranjero',
};

function csv(valor) {
  const s = valor === null || valor === undefined ? '' : String(valor);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

function principal(argv) {
  const args = argv.slice(2);
  if (args.length === 0 || args.includes('--ayuda') || args.includes('-h') || args.includes('--help')) {
    console.log(AYUDA);
    return args.length === 0 ? 2 : 0;
  }
  const comando = args[0].toLowerCase();
  if (comando !== 'validar') {
    console.error(`Comando desconocido: «${args[0]}». Use «rfc-mx validar ...» o «rfc-mx --ayuda».`);
    return 2;
  }
  const formato = args.includes('--json') ? 'json' : args.includes('--csv') ? 'csv' : 'texto';
  const resto = [];
  let entradas = [];
  for (let i = 1; i < args.length; i++) {
    const a = args[i];
    if (a === '--json' || a === '--csv') continue;
    if (a === '--archivo') {
      const ruta = args[++i];
      if (!ruta) { console.error('Falta la ruta después de --archivo.'); return 2; }
      entradas.push(readFileSync(ruta, 'utf8'));
      continue;
    }
    if (a === '-') { entradas.push(readFileSync(0, 'utf8')); continue; }
    resto.push(a);
  }
  const resultados = [...validarLista(entradas.join('\n')), ...resto.map((x) => validar(x))];
  if (resultados.length === 0) { console.error('No se recibió ningún RFC ni CURP.'); return 2; }

  if (formato === 'json') {
    console.log(JSON.stringify(resultados, null, 2));
  } else if (formato === 'csv') {
    console.log('entrada,clase,valido,tipo,motivo');
    for (const r of resultados) {
      const tipo = r.clase === 'rfc' ? r.tipo : '';
      const motivo = r.errores.map((e) => e.mensaje).join(' ');
      console.log([r.entrada.trim(), r.clase, r.valido ? 'si' : 'no', tipo, motivo].map(csv).join(','));
    }
  } else {
    for (const r of resultados) {
      const quien = r.clase === 'rfc' ? r.rfc : r.curp;
      const que = r.clase === 'rfc' ? `RFC ${NOMBRES[r.tipo] || ''}`.trim() : 'CURP';
      console.log(`${r.valido ? 'VÁLIDO   ' : 'NO VÁLIDO'}  ${quien || '(vacío)'}  ${que}`);
      for (const e of r.errores) console.log(`           - ${e.mensaje}`);
      for (const a of r.advertencias) console.log(`           · ${a}`);
    }
  }
  return resultados.every((r) => r.valido) ? 0 : 1;
}

process.exitCode = principal(process.argv);
