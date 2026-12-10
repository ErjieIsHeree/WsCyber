# UT02 — Pruebas de software y pruebas de seguridad en aplicaciones web

> Resumen de los apuntes (`T02_...pdf`) y de las diapositivas (`T02_..._pptx.pdf`).
> Idea central: **la herramienta se aprende en 20 minutos; lo que se evalúa es elegir bien los casos.**

Hilo del módulo: UT01 _encontramos_ los defectos → **UT02 los _atrapamos_ en pruebas** → UT06-09 los corregimos → y no vuelven (regresión).

---

## 1. Qué es una prueba y qué demuestra

- **Prueba automática**: programa pequeño que ejecuta el tuyo con una entrada conocida y comprueba si el resultado es el esperado. Pasa (verde) o falla (rojo, indicando qué esperaba y qué obtuvo).
- Su valor: se ejecutan **todas, en segundos, cada vez que se toca el código**. Si al arreglar algo rompes otra cosa, lo sabes al momento.
- **Dijkstra**: _«las pruebas pueden demostrar la presencia de errores, pero nunca su ausencia»_. Probarlo todo es imposible (un campo de 40 caracteres tiene más combinaciones que átomos la Tierra) → hay que **elegir bien los pocos casos**.

| Una prueba SÍ demuestra              | Una prueba NO demuestra      |
| ------------------------------------ | ---------------------------- |
| Que en _este_ caso funciona          | Que el programa sea correcto |
| Que un fallo concreto ya no vuelve   | Que sea seguro               |
| Que el comportamiento no ha cambiado | Que no queden defectos       |

### Por qué es un asunto de seguridad

1. **Detectar antes de producción**: una prueba con `<img src=x onerror=...>` revela que la página no filtra la entrada.
2. **Impedir que un fallo corregido vuelva** (dentro de seis meses alguien lo reintroduce sin enterarse).
3. **Permitir el despliegue automático** (UT13): sin pruebas fiables nadie se atreve a automatizarlo. Es la razón decisiva del módulo.

### El coste de encontrar tarde

| Fase en que se detecta | Coste relativo |
| ---------------------- | -------------- |
| Diseño                 | 1×             |
| Programando            | 5×             |
| En pruebas             | 10×            |
| En producción          | 30–100×        |

Es la justificación económica del **S-SDLC** (UT01): adelantar la seguridad es pagar 1 en vez de 30. Si además es una vulnerabilidad explotada, se suma la gestión del incidente, la **notificación a la AEPD en 72 h** si hay datos personales (art. 33 RGPD) y el daño de imagen.

---

## 2. Conceptos clave

### 2.1. Error ≠ defecto ≠ fallo

| Término           | Qué es                           | Ejemplo                                  |
| ----------------- | -------------------------------- | ---------------------------------------- |
| **Error**         | La equivocación de una persona   | El programador olvida filtrar la entrada |
| **Defecto (bug)** | La huella del error en el código | `elemento.innerHTML = dato`              |
| **Fallo**         | Lo que se observa al ejecutar    | Se ejecuta código del atacante           |

En un informe de auditoría: qué se ha **observado** (fallo) y qué lo **provoca** (defecto). Es la diferencia entre un informe profesional y una queja.

### 2.2. Niveles de prueba (pirámide)

| Nivel             | Qué prueba                         | Tarda        | Herramienta                  |
| ----------------- | ---------------------------------- | ------------ | ---------------------------- |
| **Unitaria**      | Una función aislada                | Milisegundos | Vitest                       |
| **Integración**   | Una ruta de la API con sus piezas  | Segundos     | Supertest                    |
| **Sistema (E2E)** | La app entera en un navegador real | Minutos      | Playwright (solo mencionado) |
| **Aceptación**    | Que es lo que pidió el cliente     | Variable     | Revisión con el cliente      |

**Muchas unitarias, algunas de integración, pocas de sistema.** Si se invierte la pirámide, la batería tarda tanto que el equipo la desactiva, y una prueba desactivada no protege de nada.

Dos tipos con nombre propio:

- **Regresión**: se repiten siempre para comprobar que lo que funcionaba sigue funcionando. **Regla del módulo: cada vulnerabilidad corregida deja una prueba detrás**, o volverá.
- **Humo (smoke)**: un puñado mínimo que comprueba que la app arranca y responde. Lo mira el sistema de despliegue tras desplegar (los apuntes lo sitúan en la UT13; las diapositivas, en la UT14).

### 2.3. Tipos de prueba

- **Funcional**: que haga lo que debe (el total con IVA sale bien).
- **No funcional**: cómo lo hace (velocidad, carga, accesibilidad, **seguridad**).

Según lo que se sepa del código:

| Técnica     | Qué se ve             | Equivalente en el módulo               |
| ----------- | --------------------- | -------------------------------------- |
| Caja blanca | El código             | Análisis estático (SAST, UT13)         |
| Caja negra  | Solo la app por fuera | Ataque a la app en marcha (DAST, UT13) |
| Caja gris   | Algo de documentación | Auditoría con la arquitectura delante  |

### 2.4. Cómo elegir los casos (lo más importante)

**a) Partición de equivalencia** — dividir las entradas en grupos que el programa trata igual y probar un ejemplo de cada uno. Importe válido 0–10 000 €:

| Grupo               | Ejemplo                       | Esperado  |
| ------------------- | ----------------------------- | --------- |
| Por debajo          | −5                            | Rechazado |
| Válido              | 500                           | Aceptado  |
| Por encima          | 15 000                        | Rechazado |
| **No es un número** | `"500"`, `null`, `[]`, `true` | Rechazado |

El cuarto grupo es el que casi nadie recuerda y donde están los defectos. **Trampa de JavaScript**: `isNaN` convierte tipos por su cuenta:

```js
isNaN("100"); // false -> parece un número
isNaN(null); // false
isNaN([]); // false
Number.isFinite("500"); // false -> correcto, no convierte nada
Number.isFinite(500); // true
```

→ Validar con **`Number.isFinite(valor)`**, nunca con `isNaN`.

**b) Valores límite** — los fallos se concentran en las fronteras (`<` vs `<=`). Por cada frontera, tres valores: justo debajo, la frontera y justo encima.

| Frontera | Casos                       |
| -------- | --------------------------- |
| 0        | −0.01, 0, 0.01              |
| 10 000   | 9 999.99, 10 000, 10 000.01 |

También es técnica de seguridad: longitud máxima de un campo, número de intentos de login o tamaño máximo de fichero son fronteras que **un atacante prueba antes que nadie**.

**c) Tabla de decisión** — varias condiciones a la vez → todas las combinaciones:

| Regla | ¿Sesión? | ¿Propietario? | Resultado                                     |
| ----- | -------- | ------------- | --------------------------------------------- |
| R1    | Sí       | Sí            | Puede editar                                  |
| R2    | Sí       | No            | **403** Prohibido (sé quién eres y no puedes) |
| R3    | No       | —             | **401** No identificado (no sé quién eres)    |

**d) Transición de estados** — si algo tiene estados (`abierto → en_tramite → cerrado`), se prueban los cambios válidos y **sobre todo los prohibidos**. Reabrir un expediente cerrado no es solo un fallo funcional: suele ser un **fallo de permisos**.

**e) Cobertura** — porcentaje de código que las pruebas han llegado a ejecutar.

| Tipo          | Qué exige                                   |
| ------------- | ------------------------------------------- |
| De sentencias | Que cada línea se ejecute al menos una vez  |
| **De ramas**  | Que cada `if` se pruebe por sus dos caminos |

```js
function descuento(importe, socio) {
    if (importe > 100 && socio) return importe * 0.9;
    return importe;
}
```

Con un solo caso `(120, true)` → 100 % de sentencias sin haber probado casi nada. Por eso se exige **cobertura de ramas**.

> ⚠️ La cobertura mide lo que se **ejecuta**, no lo que se **comprueba**. Pruebas sin ningún `expect` pueden llegar al 100 %. Úsala para ver qué falta, nunca como objetivo.

### 2.5. Del caso de uso al caso de abuso

| Caso de uso         | Caso de abuso                                | Qué revela                         |
| ------------------- | -------------------------------------------- | ---------------------------------- |
| «Escribe tu nombre» | `<img src=x onerror=alert(1)>`               | La salida no se codifica (XSS)     |
| «Busca por titular» | `a&perfil=admin` (UT01)                      | Inyección de parámetros            |
| «Busca por titular» | `' OR 1=1 --`                                | La consulta se puede torcer (SQLi) |
| «Filtra la lista»   | Patrón que hace trabajar al servidor minutos | ReDoS                              |
| «Sube un PDF»       | Fichero de 2 GB o `.svg` con código          | Límites / contenido activo         |
| «Inicia sesión»     | 5 000 contraseñas                            | Falta de limitación de intentos    |

**Regla: por cada caso de uso, al menos un caso de abuso convertido en prueba.** Se aprende con una pregunta: _¿y si meto esto?_

**ReDoS** — JavaScript hace una sola cosa a la vez (UT01). Una regex mal construida con grupos anidados tarda muchísimo ante cierta entrada:

```js
const patron = /^([A-Za-z0-9]+\s?)+$/; // grupos anidados
patron.test("aaaaaaaaaaaaaaaaaaaaaaaaaaaaa!"); // tarda una eternidad
```

Tiempos orientativos: 24 letras ≈ 2 s · 26 ≈ 9 s · 28 ≈ 36 s · 30 ≈ 2 min. Una sola petición así deja sin servicio a **todos** los usuarios → en seguridad, **el tiempo también es una comprobación**: si tarda demasiado, la prueba falla.

---

## 3. Taller guiado (Vitest + Supertest)

Estructura que se construye:

```
gestoria-pruebas/
├── package.json
├── src/   reglas.js · server.js · index.js
└── test/  reglas.test.js · api.test.js · datos.test.js · seguridad.test.js · tiempo.test.js
```

Los ficheros de prueba **deben acabar en `.test.js`** o Vitest no los encuentra.

| Paso | Qué se hace                                            | Idea clave                                                                                                                                                                 |
| ---- | ------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | `npm init -y` + `npm pkg set type=module`              | Usar `import` en lugar de `require`                                                                                                                                        |
| 2    | `npm install --save-dev vitest`                        | `--save-dev`: solo para desarrollo; las pruebas no se despliegan                                                                                                           |
| 3    | Scripts `test` (`vitest`) y `test:ci` (`vitest run`)   | Modo vigilancia vs. ejecutar una vez (entregas y CI)                                                                                                                       |
| 4    | `src/reglas.js` con `totalConIva()`                    | Valida con `Number.isFinite` y lanza `TypeError`                                                                                                                           |
| 5–6  | Primera prueba con `describe` / `it` / `expect`        | `it` se lee como una frase                                                                                                                                                 |
| 7    | Romper la prueba a propósito                           | Leer un fallo: Expected (−) vs Received (+), fichero:línea:columna. **¿Está mal la prueba o el código?**                                                                   |
| 8    | `it.each([...])`                                       | Muchos casos de golpe; `$importe` se sustituye en el nombre                                                                                                                |
| 9    | `beforeEach`                                           | Cada prueba parte de los mismos datos; evita dependencias de orden                                                                                                         |
| 10   | Supertest sobre Express                                | **`server.js` exporta `app`, `index.js` hace `listen`** (fallo nº 1 de la práctica). Supertest prueba sin ocupar puerto; con un _agente_ recuerda cookies (sesiones, UT07) |
| 11   | Cobertura con `@vitest/coverage-v8`                    | `reportOnFailure: true` imprescindible: sin él, si alguna prueba falla no sale la cobertura y no avisa                                                                     |
| 12   | `renderizarFila()` + `seguridad.test.js`               | Las pruebas **fallan a propósito**: demuestran un XSS de forma automática y repetible                                                                                      |
| 13   | `validarNombre()` + `tiempo.test.js`                   | Cronometrar con `performance.now()` y exigir `< 100 ms` → demuestra ReDoS                                                                                                  |
| 16   | `npx eslint src test` y `npm audit --audit-level=high` | Dos comprobaciones sin escribir pruebas: patrones peligrosos y librerías con fallos conocidos                                                                              |

**Lectura de la tabla de cobertura**: `% Stmts` (sentencias), **`% Branch` (el que importa)**, `% Funcs`, `Uncovered Line #s` (tu lista de tareas). En el HTML (`coverage/index.html`): rojo = nunca ejecutado; amarillo = `if` con un solo camino probado.

**Qué comprueba una prueba de seguridad**: no que el programa «no se rompa», sino que **el dato del usuario sale como texto y no como estructura de la página**.

### Comandos

| Quiero…                   | Escribo                                          |
| ------------------------- | ------------------------------------------------ |
| Ejecutar mientras trabajo | `npm test` (salir con `q`)                       |
| Ejecutar una vez          | `npm run test:ci`                                |
| Ver cobertura             | `npm run test:cov` (necesita `vitest.config.js`) |
| Solo unas pruebas         | `npx vitest run -t "seguridad"`                  |
| Parar en el primer fallo  | `npx vitest run --bail=1`                        |

### Errores frecuentes

| Mensaje                                        | Causa → solución                                       |
| ---------------------------------------------- | ------------------------------------------------------ |
| `No test files found`                          | El fichero no acaba en `.test.js` o no está en `test/` |
| `Cannot use import statement outside a module` | Falta `"type": "module"`                               |
| `Cannot find module '../src/reglas.js'`        | Ruta mal escrita                                       |
| `app.listen is not a function`                 | `listen` está en `server.js`; muévelo a `index.js`     |
| `ReferenceError: expect is not defined`        | Falta `import { expect } from "vitest"`                |
| La terminal no vuelve                          | Modo vigilancia → `q`                                  |
| `npm ERR! missing script: test`                | Repetir paso 3                                         |

🔧 **Ampliación — pruebas de propiedades** (`fast-check`): describes una regla que siempre debe cumplirse («escapar un texto nunca produce `<`») y la herramienta genera cientos de entradas buscando una que la incumpla.

---

## 4. Chuleta de Vitest (Apéndice A)

| Vitest                               | Mocha + Chai (libro)  | Comprueba que…                |
| ------------------------------------ | --------------------- | ----------------------------- |
| `expect(x).toBe(5)`                  | `to.equal`            | Es exactamente 5              |
| `expect(o).toEqual({a:1})`           | `to.deep.equal`       | El objeto tiene ese contenido |
| `expect(fn).toThrow()`               | `to.throw()`          | Lanza un error                |
| `expect(l).toHaveLength(3)`          | `to.have.lengthOf(3)` | Tiene 3 elementos             |
| `expect(t).toContain("x")`           | `to.include("x")`     | Contiene eso                  |
| `expect(t).not.toContain("<script")` | —                     | No contiene eso               |
| `expect(n).toBeLessThan(100)`        | `to.be.below(100)`    | Es menor que 100              |

Glosario: **aserción** (el `expect` que decide), **caso de abuso**, **cobertura**, **ReDoS**, **regresión** (que un fallo corregido vuelva), **suite** (todas las pruebas), **TDD** (escribir la prueba antes que el código).

---

## 5. Puntos clave

1. Una prueba demuestra la presencia de fallos, nunca su ausencia.
2. Error → defecto → fallo: vocabulario preciso para informes precisos.
3. Pirámide: muchas unitarias abajo, pocas de sistema arriba.
4. Regresión (que no vuelva) y humo (que responda) permiten desplegar con confianza.
5. Elegir casos: partición de equivalencia, valores límite, tabla de decisión y transición de estados.
6. En JS, el grupo «no es un número» esconde la mayoría de defectos → `Number.isFinite`.
7. La cobertura mide lo que se ejecuta, no lo que se comprueba. Exige cobertura de ramas.
8. Por cada caso de uso, un caso de abuso convertido en prueba.
9. El tiempo también es una comprobación (ReDoS).
10. Vitest + Supertest + ESLint + `npm audit` = batería mínima y gratuita que ejecutará el pipeline de la UT13.

**La práctica (Parte A)**: no se corrige nada. Se encuentran los **siete defectos**, se documentan y se dejan **en rojo**: cada prueba roja es una evidencia, y el informe final es lo que leería la dirección de la gestoría. Flujo: elegir casos → escribir la prueba → verla fallar → documentar → (UT06) corregir.

---

## 6. Conexiones con otras asignaturas

- **Hacking Ético**: los casos de abuso son la visión del atacante convertida en prueba. Los valores límite son justo lo que se tantea al atacar (longitudes, intentos, tamaños); las cargas XSS/SQLi del taller son las que se usan en los retos. El ataque de 5 000 contraseñas enlaza con cracking y credenciales (HE 1).
- **Bastionado**: `npm audit` es la gestión de vulnerabilidades conocidas (CVE) aplicada a dependencias (Bastionado 9). El ReDoS y los límites de subida tienen contramedida también en el servicio (timeouts, tamaño máximo de petición en el proxy/servidor web, Bastionado 4). La tabla 401/403 es control de acceso (IAM, Bastionado 5).
- **Incidentes**: el coste 30–100× y la notificación en 72 h a la AEPD son la otra cara de un defecto que llega a producción (Incidentes 10). El ReDoS es una denegación de servicio: afecta a la **D** de la tríada CID (Incidentes 1). Las lecciones aprendidas de un incidente deberían acabar como prueba de regresión (Incidentes 9).
- **Forense / evidencia**: una prueba roja reproducible es una **evidencia** de la vulnerabilidad; el informe distingue lo observado (fallo) de su causa (defecto), igual que un informe pericial separa hechos de conclusiones.
- **Normativa**: art. 33 del RGPD (notificación de brechas en 72 h).
