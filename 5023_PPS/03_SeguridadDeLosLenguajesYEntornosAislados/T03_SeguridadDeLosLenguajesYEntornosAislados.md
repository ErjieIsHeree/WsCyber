# PPS · Seguridad de los lenguajes y entornos aislados

## Tema 3. Seguridad de los lenguajes y entornos aislados (_sandboxes_)

> Resumen de `T03_SeguridadDeLosLenguajesYEntornosAislados.pdf` y de su presentación (`_pptx.pdf`).
> Idea clave: **el código propio se corrige; el código ajeno, que no podemos tocar, se encierra.**
> Pregunta de la unidad: _¿qué me protege por sí solo el lenguaje, qué me protege el sitio donde se ejecuta y qué tengo que configurar yo?_
> Es una unidad más de **configuración** que de programación (si vienes de ASIR, juegas en casa).

---

### 1. Introducción

#### 1.1. Del código propio al código ajeno

En la UT01 vimos que el mismo JavaScript es **poco peligroso en el navegador** y **muy peligroso en el servidor**. En la UT02 aprendimos a atrapar defectos con pruebas. Pero hay código que **no podemos corregir**:

`Código propio → lo corrijo` · `Código ajeno → no lo puedo tocar → lo encierro`

La respuesta ante el código ajeno no es «revisarlo mejor», sino **restringir lo que puede hacer**.

#### 1.2. Por qué aparece en el trabajo real

| Situación                                                       | Decisión que exige esta unidad                           |
| --------------------------------------------------------------- | -------------------------------------------------------- |
| Metemos en la web un chat, un mapa o un anuncio de otra empresa | ¿Lo encerramos? ¿Qué le dejamos hacer?                   |
| Cargamos una librería desde un servidor externo (CDN)           | ¿Y si atacan al proveedor y nos sirve código modificado? |
| El cliente quiere definir sus propias fórmulas                  | ¿Ejecutamos su código? ¿Dónde?                           |
| Un servicio procesa ficheros subidos por desconocidos           | ¿Qué permisos necesita realmente ese proceso?            |

---

### 2. Qué te protege el lenguaje (y qué no)

#### 2.1. Lo que sí evita JavaScript

| Protección                        | Qué evita                             | ¿La da JavaScript?                    |
| --------------------------------- | ------------------------------------- | ------------------------------------- |
| **Gestión automática de memoria** | Los fallos graves de memoria de C/C++ | Sí                                    |
| **Comprobación de límites**       | Leer más allá del final de una lista  | Sí                                    |
| **Comprobación de tipos**         | Confundir un dato con otro            | **Parcial** (convierte por su cuenta) |

Eso elimina una familia entera de vulnerabilidades, la que más titulares dio en los noventa:

| Lo que el lenguaje **sí** evita | Lo que **no** evita    |
| ------------------------------- | ---------------------- |
| Desbordamiento de búfer         | Inyección              |
| Leer fuera de una lista         | XSS                    |
| Liberar memoria dos veces       | Control de acceso roto |
| Punteros colgantes              | Secretos en el código  |

Ningún lenguaje arregla:

- Que la **lógica de permisos** esté bien hecha.
- Que no se **peguen textos del usuario** dentro de HTML, de una consulta o de un comando.
- Que las **librerías de terceros** sean de fiar.
- Que no haya **contraseñas escritas en el código**.

> **Regla de la unidad.** El lenguaje evita **fallos de bajo nivel**; los **fallos de diseño** sobreviven a cualquier cambio de lenguaje. Reescribir la aplicación de la UT01 en otro lenguaje no habría arreglado ni uno solo de sus defectos graves.

#### 2.2. Lo peligroso de JavaScript

| Patrón                                | Qué hace                                      | Por qué es peligroso                                                 | Alternativa                                           |
| ------------------------------------- | --------------------------------------------- | -------------------------------------------------------------------- | ----------------------------------------------------- |
| `eval(texto)`                         | Ejecuta un texto como programa                | Ejecución de código arbitrario; **no tiene uso legítimo** en una web | No usarlo; **analizar el dato** (p. ej. `JSON.parse`) |
| `new Function(texto)`                 | Lo mismo con otro nombre                      | Además **se escapa de muchos análisis automáticos**                  | No usarlo                                             |
| `elemento.innerHTML = dato`           | Convierte texto en etiquetas (estructura)     | Puerta del **XSS** (UT06)                                            | `textContent`                                         |
| `new RegExp(textoDelUsuario)`         | El usuario decide el patrón                   | Puede **bloquear el servidor** (ReDoS, UT02)                         | Búsqueda literal (`includes`)                         |
| `child_process` (solo servidor)       | Lanza programas del sistema                   | Inyección de comandos                                                | **Lista fija de argumentos**                          |
| `obj.__proto__` (prototype pollution) | Modifica el objeto base del que heredan todos | Afecta a **todo** el programa                                        | No fusionar objetos sin validar claves                |

---

### 3. El navegador sí es una caja cerrada

Visitamos webs desconocidas a diario y no pasa nada porque **el navegador encierra el código de cada sitio**, sin que nadie tenga que configurarlo:

| Defensa                            | Qué hace                                                      |
| ---------------------------------- | ------------------------------------------------------------- |
| **Un proceso por sitio**           | Lo que ocurre en una pestaña no alcanza a las demás           |
| **Política de mismo origen** (SOP) | Una página solo puede leer datos de **su propio origen**      |
| **Permisos**                       | Cámara, micrófono o ubicación requieren que el usuario acepte |
| **Sin acceso al equipo**           | Una web no puede leer tus ficheros ni ejecutar programas      |

#### 3.1. Qué es un «origen»

**Origen = protocolo (esquema) + dominio + puerto.** Si cambia uno, ya es otro origen. Referencia: `https://gestoria.example:443`

| Dirección                       | ¿Mismo origen? | Por qué                                         |
| ------------------------------- | -------------- | ----------------------------------------------- |
| `https://gestoria.example/app`  | **Sí**         | Coinciden las tres cosas                        |
| `http://gestoria.example`       | No             | Protocolo distinto                              |
| `https://api.gestoria.example`  | No             | Dominio distinto (un subdominio también cuenta) |
| `https://gestoria.example:8443` | No             | Puerto distinto                                 |

La regla la **impone el navegador** y solo la **relaja el servidor de destino** con una cabecera (CORS), **nunca el código del cliente**.

#### 3.2. Por qué la caja no detiene un XSS

- La SOP protege tu sitio **de los demás sitios**, y lo hace muy bien.
- Pero un XSS se ejecuta **dentro de tu propio origen**: para el navegador, **ese código eres tú**.
- Por eso puede leer el DOM, las **cookies sin `HttpOnly`** y enviar lo que quiera a donde quiera, con todos tus permisos.

> **La caja protege de lo que está fuera, no de lo que ya está dentro.** Protege al usuario de las páginas, no a tu sitio de sus propios fallos. De ahí las tres defensas del apartado siguiente.

---

### 4. Tres defensas que se configuran en el servidor

#### 4.1. Defensa 1: `iframe` con `sandbox`

Un `<iframe>` es una página dentro de otra. Si el contenido es de otra empresa, se encierra: **se prohíbe todo y se devuelven los permisos de uno en uno**, solo los imprescindibles.

```html
<!-- Sin sandbox: el contenido ajeno tiene todas las capacidades -->
<iframe src="https://widget.tercero.example/chat"></iframe>

<!-- Con sandbox: se prohíbe todo y se concede solo lo imprescindible -->
<iframe src="https://widget.tercero.example/chat" sandbox="allow-scripts allow-forms"></iframe>
```

| Valor               | Qué permite                                                                                   |
| ------------------- | --------------------------------------------------------------------------------------------- |
| _(vacío)_           | **Nada**: ni scripts, ni formularios, ni navegar la página que lo contiene, ni abrir ventanas |
| `allow-scripts`     | Ejecutar JavaScript                                                                           |
| `allow-forms`       | Enviar formularios                                                                            |
| `allow-same-origin` | Conservar su origen real                                                                      |

- Con `sandbox`, el contenido recibe un **origen nulo**: `window.origin` vale `"null"`.
- ⚠ **Error de configuración más habitual:** `allow-scripts` + `allow-same-origin` sobre contenido **del mismo origen** anula la contención: el contenido recupera los permisos de la página que lo aloja (puede incluso quitarse el atributo `sandbox`). Si hacen falta ambos, el contenido debe servirse desde **otro dominio o subdominio**.

#### 4.2. Defensa 2: CSP (Content Security Policy)

Cabecera que envía el servidor y que el navegador obedece: **de dónde puede cargar cosas y qué puede ejecutar**.

```http
Content-Security-Policy: default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'
```

| Directiva                | Qué consigue                                                                      |
| ------------------------ | --------------------------------------------------------------------------------- |
| `default-src 'self'`     | Por defecto solo se cargan recursos de **nuestro propio sitio**                   |
| `script-src 'self'`      | Solo se ejecutan nuestros scripts: **un script en línea inyectado no se ejecuta** |
| `object-src 'none'`      | Prohíbe contenidos incrustados antiguos (plugins)                                 |
| `base-uri 'none'`        | Impide cambiar la URL base de los enlaces relativos                               |
| `frame-ancestors 'none'` | Impide que nuestra página se meta en un `<iframe>` ajeno (**clickjacking**)       |
| `form-action`            | Limita a dónde pueden enviarse los formularios                                    |

- Es una **segunda línea de defensa** (red de seguridad): **no sustituye a escapar la salida**; si hay XSS, el XSS sigue ahí, pero se limita el daño.
- ⚠ Añadir `'unsafe-inline'` vuelve a permitir cualquier script metido en la página → **deja la política sin valor**.
- Para activarla en una aplicación existente sin romper nada, primero se usa el modo **solo informar**: `Content-Security-Policy-Report-Only: default-src 'self'`.
- Al violarla, el navegador escribe en consola: _«Executing inline script violates the following Content Security Policy directive…»_.

#### 4.3. Defensa 3: SRI (Subresource Integrity)

Si cargamos una librería desde un servidor externo, exigimos que su contenido coincida con una **huella (hash)** conocida:

```html
<script
    src="https://cdn.example/lib.min.js"
    integrity="sha384-oqVuAfXRKap7fdgcCY5uykM6+R9GqQ8K/uxy9rx7HNQlGYl1kPzQho1wx4JwY8wC"
    crossorigin="anonymous"
></script>
```

`Calculo la huella → la pongo en el HTML → el navegador descarga → recalcula → ¿coincide? Si no, lo bloquea`

- Si el fichero cambia **un solo byte**, el navegador lo rechaza y no lo ejecuta.
- Es la protección directa frente al caso que más daño hace: **que ataquen al proveedor** (cadena de suministro) y empiece a servir código distinto.
- `crossorigin="anonymous"` es **obligatorio**: sin él el navegador no puede verificar un recurso de otro origen y lo bloquea siempre.

---

### 5. En el servidor no hay caja: hay que construirla

| En el navegador          | En el servidor (Node)                           |
| ------------------------ | ----------------------------------------------- |
| Caja de serie            | **No hay caja**                                 |
| Mismo origen             | El proceso puede todo lo que pueda su usuario   |
| No lee el disco          | Lee, escribe, abre conexiones y lanza programas |
| Te protege el fabricante | **El aislamiento lo construyes tú**             |

- El módulo **`vm` de Node parece crear un entorno aislado, pero no lo es**: su propia documentación oficial advierte de que **no es un mecanismo de seguridad** y no debe usarse para código no confiable. Se ejecuta **en el mismo proceso** que la aplicación → no hay pared real. Sirve para separar nombres, no para contener.

> **Conclusión.** El aislamiento no se consigue dentro del lenguaje: se consigue **fuera**, en el navegador o en el **sistema operativo**.

| Alternativa real                      | Qué aporta                                                                        |
| ------------------------------------- | --------------------------------------------------------------------------------- |
| **Contenedor (Docker)**               | Aísla ficheros, red, procesos y consumo de recursos. **Es el estándar**           |
| **Permisos de Node** (`--permission`) | Limita a qué ficheros y capacidades accede el proceso                             |
| **Deno**                              | Entorno alternativo: por defecto **no deja acceder a nada** sin permiso explícito |
| **Máquina virtual o microVM**         | Aislamiento máximo, para código realmente hostil                                  |

#### 5.1. Niveles de aislamiento

| Nivel | Nombre           | Qué hace                                                                              |
| ----- | ---------------- | ------------------------------------------------------------------------------------- |
| 0     | Ninguno          | El código hace lo que quiera                                                          |
| 1     | «Lógico» (`vm`)  | Restricciones dentro del propio lenguaje → **NO es seguridad** (coste cero, no aísla) |
| 2     | Proceso limitado | Usuario sin privilegios y límites de recursos                                         |
| 3     | **Contenedor**   | Ficheros, red, procesos y memoria aislados ← **estándar** (lo de la práctica)         |
| 4     | Máquina virtual  | También se aísla el **núcleo** del sistema (más fuerte y más caro)                    |
| 5     | Equipo separado  | Máquina y red aparte                                                                  |

**El nivel se elige según de quién venga el código**, no por lo cómodo que resulte configurarlo:

| De quién viene el código                | Nivel recomendado |
| --------------------------------------- | ----------------- |
| Nuestro                                 | 2–3               |
| De un cliente identificado con contrato | 3                 |
| De cualquiera en internet               | 4                 |
| Malware que queremos analizar           | 5                 |

⚠ **Un contenedor no es una máquina virtual:** comparte el núcleo con el anfitrión. Para código realmente peligroso hay que subir de nivel.

---

### 6. El contenedor endurecido, opción a opción

Cada opción cierra una vía concreta, y **hay que saber decir cuál** (es lo que se pregunta en la defensa oral):

| Opción                             | Qué impide                                                                   |
| ---------------------------------- | ---------------------------------------------------------------------------- |
| `--user 10001`                     | Que el proceso sea **administrador** dentro del contenedor                   |
| `--read-only`                      | Que **escriba** o modifique ficheros                                         |
| `--cap-drop=ALL`                   | Que use **privilegios especiales** del sistema (capabilities)                |
| `--security-opt=no-new-privileges` | Que **gane privilegios** por el camino (p. ej. binarios setuid)              |
| `--network=none`                   | Que se conecte a internet o a la **red interna**                             |
| `--memory=256m`                    | Que **agote la memoria** del equipo                                          |
| `--pids-limit=64`                  | Que cree **procesos sin parar** (fork bomb)                                  |
| `-v fichero:ruta:ro`               | Que modifique los **datos de entrada**                                       |
| `--rm`                             | Que queden restos: se destruye al terminar, **sin estado entre ejecuciones** |

#### 6.1. Lo que anula todo lo anterior (nunca usar)

| Error                                                   | Por qué es grave                                                        | Excusa típica de tutorial        |
| ------------------------------------------------------- | ----------------------------------------------------------------------- | -------------------------------- |
| `--privileged`                                          | Devuelve casi todos los permisos del anfitrión; **anula el `cap-drop`** | «Para que funcione»              |
| Montar el **socket de Docker** (`/var/run/docker.sock`) | Control total de la máquina = **ser administrador**                     | «Para poder lanzar contenedores» |
| Montar la **raíz del equipo** (`-v /:/host`)            | Todos los ficheros al alcance; **anula el aislamiento de ficheros**     | «Para no pelearme con rutas»     |

Las tres aparecen en tutoriales y las tres **están penalizadas en la práctica**.

---

### 7. Quién dice en España cómo configurar esto: CCN-STIC

En un entorno profesional las decisiones de configuración **no se improvisan: se justifican con una guía**.

| Qué es       | Para qué sirve                                                                              |
| ------------ | ------------------------------------------------------------------------------------------- |
| **CCN**      | Centro Criptológico Nacional, adscrito al CNI                                               |
| **CCN-STIC** | Guías oficiales de **configuración segura**: cómo dejar un sistema para considerarlo seguro |
| **CCN-CERT** | Equipo de respuesta a incidentes: avisos, informes de amenazas y apoyo ante ataques         |

| Situación                                             | Por qué aplican                                                           |
| ----------------------------------------------------- | ------------------------------------------------------------------------- |
| Trabajas en la Administración                         | **Obligatorias** en el ámbito del **Esquema Nacional de Seguridad** (ENS) |
| Trabajas en una empresa que vende a la Administración | El **pliego** te las exigirá                                              |
| Trabajas en cualquier empresa privada                 | No obligatorias, pero gratuitas, en español y muy concretas               |

- **OWASP** te dice **qué falla y por qué**; una guía **CCN-STIC** te dice **cómo tiene que quedar configurado** un producto concreto, opción por opción. Son complementarias (en la UT05 se fija el nivel con ASVS y la guía dice cómo llegar a él).
- **Cómo se usan:** 1) buscar la guía del producto en `ccn-cert.cni.es`; 2) localizar el apartado de tu caso; 3) aplicarlo **citando guía y apartado** en la documentación del despliegue; 4) lo que no se aplique se **justifica por escrito** como excepción (UT13).
- Lo que se pide: **saber qué son, que existen y citarlas** al justificar una configuración. No se memorizan.
- Aplicado a esta unidad: «la configuración sigue las recomendaciones de la guía CCN-STIC de contenedores, apartado X», no «lo he puesto porque lo vi en clase».

---

### 8. Taller paso a paso

#### Paso 1. Comprobar la política de mismo origen

Con dos servidores locales en los puertos 3000 y 3001, desde la consola del primero:

```js
fetch("http://localhost:3001/api/datos")
    .then(r => r.json())
    .catch(e => console.log("Bloqueado:", e.message));
```

El navegador bloquea la lectura (puerto distinto = otro origen) salvo que el segundo servidor lo autorice con una cabecera.

#### Paso 2. Encerrar contenido de terceros

```html
<!-- widget.html: hace de "contenido ajeno" -->
<p id="log">Widget cargado.</p>
<script>
    const log = document.getElementById("log");
    log.textContent += " Origen: " + window.origin + ".";
    try {
        top.location = "http://localhost:3000/robado";
    } catch (e) {
        // intenta llevarse la página
        log.textContent += " El navegador ha rechazado el intento.";
    }
</script>
```

Sin `sandbox` consigue redirigir la página principal. Con `sandbox="allow-scripts"` no, y `window.origin` pasa a valer `"null"`.

#### Paso 3. Activar la CSP en Express

```js
// Antes de servir los ficheros
app.use((peticion, respuesta, siguiente) => {
    respuesta.setHeader(
        "Content-Security-Policy",
        "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'",
    );
    siguiente();
});
```

Un `<script>` en línea deja de ejecutarse y aparece un aviso de violación en la consola.

#### Paso 4. Calcular la huella para SRI

```bash
curl -s http://localhost:3001/lib.js | openssl dgst -sha384 -binary | openssl base64 -A
```

El resultado (precedido de `sha384-`) se pega en `integrity`.

#### Paso 5. Ejecutar código ajeno dentro de un contenedor

```bash
docker run --rm \
  --user 10001:10001 \
  --read-only --tmpfs /tmp:rw,size=16m \
  --cap-drop=ALL \
  --security-opt=no-new-privileges \
  --network=none \
  --memory=256m --memory-swap=256m --pids-limit=64 --cpus=0.5 \
  -v "$PWD/entrada:/entrada:ro" \
  --workdir /tmp \
  node:22-slim node /entrada/script.js
```

En una frase: ejecuta el script como **usuario sin privilegios**, **sin poder escribir** (salvo un `/tmp` pequeño en memoria), **sin red**, con **memoria y procesos limitados**, y **destruye el contenedor** al terminar.

> **Windows:** en Git Bash, sustituye `$PWD` por `$(pwd -W)` y antepón `MSYS_NO_PATHCONV=1`. En PowerShell, usa `${PWD}` (detalle en el paso 5.2 de la práctica).

#### Paso 6. Comprobar que el aislamiento funciona

**Hay que verificarlo, no suponerlo**, restricción por restricción, dentro del contenedor:

| Comprobación                          | Qué debe pasar                                       | Ejemplo de salida              |
| ------------------------------------- | ---------------------------------------------------- | ------------------------------ |
| Con qué usuario se ejecuta            | **No** debe ser administrador (0)                    | `UID: 10001`                   |
| Escribir un fichero en la raíz        | Debe **fallar**                                      | `EROFS: read-only file system` |
| Escribir en el directorio temporal    | Debe **funcionar** (si no, el sandbox es inservible) | `escrito OK`                   |
| Leer un fichero protegido del sistema | Debe **fallar**                                      |                                |
| Conectarse a internet                 | Debe **fallar**                                      | `fetch failed`                 |
| Reservar más memoria de la permitida  | Debe abortarse **sin afectar al equipo**             |                                |
| Un cálculo normal                     | Debe **funcionar** y dar el resultado correcto       |                                |

> Las comprobaciones de **uso legítimo** (escribir en `/tmp`, el cálculo normal) son tan importantes como las demás: **un aislamiento que también impide trabajar no sirve**. Es la diferencia entre **contener** y **bloquear** (pregunta 5.5 de la práctica).

---

### 9. Restringir frente a aislar (cierre del bloque 1)

| Restringir                              | Aislar                                   |
| --------------------------------------- | ---------------------------------------- |
| La defensa vive **dentro** del programa | La barrera está **fuera**                |
| Si falla, **no queda nada**             | Si falla el código, **la barrera sigue** |
| Ej.: una lista de funciones permitidas  | Ej.: el contenedor de la práctica        |

Con esto se cierra el bloque 1 del módulo: **leer código (UT01), probarlo (UT02) y contener lo que no se puede corregir (UT03)**.

---

### 10. Puntos clave

1. El lenguaje evita **fallos de bajo nivel**; no evita **fallos de diseño**.
2. Lo peligroso de JavaScript: `eval`/`Function`, `innerHTML`, patrones que decide el usuario, contaminación de prototipos y, en el servidor, lanzar programas del sistema.
3. El navegador es una caja bien cerrada: **un proceso por sitio, política de mismo origen y permisos**.
4. **Origen = protocolo + dominio + puerto.** Si cambia uno, es otro origen.
5. La SOP **no detiene un XSS**: el código inyectado ya está dentro.
6. Tres defensas que se configuran: **`iframe sandbox`, CSP y SRI**.
7. Cuidado con **`allow-scripts` + `allow-same-origin`** en el mismo origen: anula la contención. Y con **`'unsafe-inline'`** en la CSP.
8. En el servidor no hay caja: **`vm` no es un mecanismo de seguridad**, según su propia documentación.
9. El aislamiento real lo da el **sistema operativo**: contenedor, permisos o máquina virtual. **Un contenedor no es una VM.**
10. El aislamiento **se comprueba con pruebas**, incluida una que verifique que el uso legítimo sigue funcionando.

---

### Chuleta (Apéndice A)

| Se escribe                                    | Dónde                    | Para qué                               |
| --------------------------------------------- | ------------------------ | -------------------------------------- |
| `sandbox="allow-scripts"`                     | En el `<iframe>`         | Encerrar contenido de terceros         |
| `Content-Security-Policy: default-src 'self'` | Cabecera de respuesta    | Limitar qué se puede cargar y ejecutar |
| `integrity="sha384-..."`                      | En el `<script>` externo | Rechazar el fichero si ha cambiado     |

```bash
docker run --rm --user 10001:10001 --read-only --cap-drop=ALL \
  --security-opt=no-new-privileges --network=none \
  --memory=256m --pids-limit=64 imagen comando
```

---

### Glosario

| Término                      | Significado                                                                              |
| ---------------------------- | ---------------------------------------------------------------------------------------- |
| **Sandbox**                  | Entorno donde algo se ejecuta con permisos recortados a propósito                        |
| **Origen**                   | Protocolo + dominio + puerto                                                             |
| **Política de mismo origen** | Regla del navegador que impide a un sitio leer datos de otro                             |
| **CSP**                      | Política que dice al navegador qué puede cargar y ejecutar                               |
| **SRI**                      | Huella que valida un fichero de terceros                                                 |
| **Contenedor**               | Entorno aislado que **comparte el núcleo** del sistema                                   |
| **Clickjacking**             | Meter tu página en un `iframe` ajeno para engañar al usuario y que pulse donde no quiere |
| **CCN-STIC**                 | Guías oficiales españolas de configuración segura (CCN)                                  |

---

### Conexiones con otros temas y asignaturas

| Apartado                                 | Conecta con                                                            | Relación                                                                            |
| ---------------------------------------- | ---------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| 2 (lenguaje vs. diseño)                  | PPS 1 · PPS (codificación segura, UT06)                                | Los defectos de la app de la UT01 son de diseño: cambiar de lenguaje no los arregla |
| 2.2 (`RegExp` del usuario)               | PPS 2 (ReDoS)                                                          | El mismo ataque, ahora visto como patrón peligroso del lenguaje                     |
| 2.2 (`eval`, `child_process`)            | Hacking Ético 2 (shell) · Hacking Ético (explotación web)              | Ejecución de código y de comandos: lo que busca el atacante                         |
| 3 (origen, SOP) · 4 (cabeceras)          | PPS 1 (HTTP, navegador) · Hacking Ético 3 (HTTP visto desde fuera)     | Las cabeceras de seguridad se ven en el reconocimiento y delatan el bastionado      |
| 4.2 (CSP, `frame-ancestors`)             | Bastionado 4 (servicios web)                                           | Las cabeceras de seguridad se configuran también en nginx/Apache                    |
| 4.3 (SRI, proveedor atacado)             | Bastionado 9 (dependencias, CVE) · Incidentes 3 (cadena de suministro) | Ataque a la cadena de suministro: confiar en terceros con verificación              |
| 5.1 (niveles: malware → equipo separado) | Forense 1 · `vb_machines/` del laboratorio                             | El código hostil se analiza en máquinas aisladas, nunca en el host                  |
| 6 (contenedor endurecido)                | Bastionado 3 (hardening SO) · Bastionado 7 (contenedores)              | Mínimo privilegio y mínima superficie aplicados al contenedor                       |
| 6.1 (`--privileged`, socket de Docker)   | Hacking Ético 2 (escalada de privilegios)                              | Escapar de un contenedor mal configurado es una técnica clásica de escalada         |
| 6 (`--memory`, `--pids-limit`)           | Incidentes 3 (DoS) · Bastionado 4 (rate limiting)                      | Límites de recursos = defensa de la disponibilidad                                  |
| 7 (CCN-STIC, ENS)                        | Bastionado 3 (auditoría de hardening) · Incidentes 5 · Normativa       | Las guías justifican cada opción en una auditoría y son obligatorias en el ENS      |
| 8 paso 6 (verificar el aislamiento)      | PPS 2 (pruebas)                                                        | El aislamiento también se prueba, con casos de abuso y de uso legítimo              |

---

### Para ampliar

- **MDN Web Docs** (en español): Política del mismo origen, atributo `sandbox`, CSP, Integridad de subrecursos.
- Documentación de **Node.js**: módulo `vm` (aviso de seguridad) y modelo de permisos (`--permission`).
- Documentación de **Docker**: opciones de seguridad en tiempo de ejecución.
- Guías **CCN-STIC** en `ccn-cert.cni.es`.
- Romero Ternero et al., _Puesta en producción segura_ (Paraninfo): obra de referencia del módulo.
