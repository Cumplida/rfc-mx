import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { validarRfc, validarCurp, validarLista, digitoVerificadorRfc, digitoVerificadorCurp } from '../src/index.js';

const aqui = dirname(fileURLToPath(import.meta.url));
const casos = JSON.parse(readFileSync(join(aqui, '..', '..', 'casos.json'), 'utf8'));

function revisarComun(r, c) {
  assert.equal(r.valido, c.valido, 'valido');
  assert.deepEqual(r.errores.map((e) => e.codigo), c.errores, 'códigos de error');
  if ('digito_esperado' in c) assert.equal(r.digitoEsperado, c.digito_esperado, 'dígito esperado');
  if ('mensaje' in c) assert.equal(r.errores[0].mensaje, c.mensaje, 'mensaje');
  if ('advertencia_contiene' in c) {
    assert.ok(r.advertencias.some((a) => a.includes(c.advertencia_contiene)), `advertencia con «${c.advertencia_contiene}»`);
  }
  for (const e of r.errores) assert.ok(e.mensaje.length > 20, 'todo error explica el porqué');
}

for (const c of casos.rfc) {
  test(`RFC: ${c.nombre}`, () => {
    const r = validarRfc(c.entrada);
    revisarComun(r, c);
    assert.equal(r.tipo, c.tipo, 'tipo');
    if ('rfc' in c) assert.equal(r.rfc, c.rfc, 'normalizado');
  });
}

for (const c of casos.curp) {
  test(`CURP: ${c.nombre}`, () => {
    const r = validarCurp(c.entrada, { hoy: casos.hoy });
    revisarComun(r, c);
    for (const [clave, prop] of [['fecha_de_nacimiento', 'fechaDeNacimiento'], ['sexo', 'sexo'], ['entidad', 'entidad']]) {
      if (clave in c) assert.equal(r[prop], c[clave], clave);
    }
  });
}

test('Lista mezclada de RFC y CURP', () => {
  const rs = validarLista(casos.lista.entrada, { hoy: casos.hoy });
  assert.deepEqual(rs.map((r) => r.clase), casos.lista.clases);
  assert.deepEqual(rs.map((r) => r.valido), casos.lista.validos);
});

test('Dígitos verificadores sueltos', () => {
  assert.equal(digitoVerificadorRfc('ZZZ991231AB'), '2');
  assert.equal(digitoVerificadorCurp('ZAZZ800101HNEZZZ0'), '1');
  assert.throws(() => digitoVerificadorRfc('ABC'));
});

test('Línea de comandos: código de salida y CSV', () => {
  const cli = join(aqui, '..', 'bin', 'cli.js');
  const salida = execFileSync(process.execPath, [cli, 'validar', 'XAXX010101000', '--csv'], { encoding: 'utf8' });
  assert.match(salida, /^entrada,clase,valido,tipo,motivo/);
  assert.match(salida, /XAXX010101000,rfc,si,generico_nacional,/);
  assert.throws(() => execFileSync(process.execPath, [cli, 'VALIDAR', 'ZZZ991231AB3'], { stdio: 'pipe' }), (e) => e.status === 1);
});
