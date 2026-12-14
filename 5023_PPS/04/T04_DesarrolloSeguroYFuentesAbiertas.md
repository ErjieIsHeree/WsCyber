# PPS · Desarrollo seguro y fuentes abiertas

## Tema 4. Desarrollo seguro y fuentes abiertas: OWASP Top 10 web y móvil

> Resumen de `T04_DesarrolloSeguroYFuentesAbiertas.pdf` y de su presentación (`.pptx.pdf`).
> Idea clave: **ponerle nombre a lo que ya sabes encontrar.** En el bloque 1 (UT01–03) encontrasteis defectos; ahora se **clasifican, se miden y se priorizan**.
> En esta unidad **no se programa**: se aprende el vocabulario común del sector y dónde buscar información fiable.
> Aviso de versiones: el libro usa el **Top 10:2021**; aquí se trabaja con el **Top 10:2025**, el vigente (equivalencias en el apartado 3.3).

`Lo encuentro (UT01–03) → Le pongo nombre (hoy) → Mido su gravedad → Lo priorizo → Lo verifico (UT05) → Lo corrijo (UT06–09)`

---

### 1. Qué es OWASP y por qué nos importa

#### 1.1. La organización

**OWASP** (_Open Worldwide Application Security Project_) es una **fundación sin ánimo de lucro** que publica gratis documentación y herramientas de seguridad en aplicaciones.

| Lo que OWASP **es**             | Lo que **no** es                     |
| ------------------------------- | ------------------------------------ |
| Fundación sin ánimo de lucro    | Un organismo oficial                 |
| Documentos gratuitos y abiertos | Una norma de obligado cumplimiento   |
| Referencia de facto del sector  | Un vendedor de herramientas          |
| Consenso de profesionales       | Una certificación                    |

Cuando un pliego, un cliente o una auditoría dicen «se verificará conforme a OWASP», todo el mundo sabe a qué se refieren.

#### 1.2. Proyectos de OWASP que se usan en el módulo

| Proyecto                 | Qué es                                                   | Dónde se usa      |
| ------------------------ | -------------------------------------------------------- | ----------------- |
| **Top 10**               | Los diez riesgos más importantes en aplicaciones web     | Esta unidad       |
| **Mobile Top 10**        | Lo mismo, para aplicaciones móviles                      | Esta unidad, UT10–11 |
| **ASVS**                 | Estándar con **requisitos verificables** (tres niveles)  | UT05              |
| **WSTG** (_Testing Guide_) | Cómo se prueba cada cosa                               | UT05 y bloque 3   |
| **Cheat Sheet Series**   | Fichas de «cómo se hace bien esto»                       | UT06–09           |
| **Juice Shop**           | Aplicación web **vulnerable a propósito** para practicar | Esta unidad       |
| **ZAP**                  | Herramienta que ataca una web buscando fallos            | UT09 y UT13       |
| **Dependency-Check**     | Busca librerías con vulnerabilidades conocidas           | UT13              |
| **SAMM**                 | Modelo de madurez del proceso de seguridad               | Mención           |

#### 1.3. Otras fuentes abiertas del sector

| Fuente                 | Quién la publica             | Para qué sirve                                   |
| ---------------------- | ---------------------------- | ------------------------------------------------ |
| **NVD**                | NIST (EE. UU.)               | Base de datos pública de vulnerabilidades (CVE)  |
| **CWE**                | MITRE                        | Catálogo de **tipos** de defecto                 |
| **KEV**                | CISA (EE. UU.)               | Vulnerabilidades que **ya se están explotando**  |
| **OSV**                | Open Source Vulnerabilities  | Vulnerabilidades de librerías de código abierto  |
| **CCN-CERT / CCN-STIC** | Centro Criptológico Nacional | Guías y avisos para la Administración española  |
| **INCIBE-CERT**        | INCIBE                       | Avisos y guías, también para pymes               |
| **NIST SP 800-218 (SSDF)** | NIST                     | Buenas prácticas de desarrollo seguro            |

> **Interoperabilidad.** El objetivo es que todos llamemos igual a lo mismo. «CWE-79 (XSS), A05:2025 Injection, CVSS 6.1» lo entiende cualquier profesional del mundo. **Ese lenguaje común es lo que se evalúa en la unidad.**

---

### 2. El vocabulario que hay que dominar

| Sigla    | Qué es                                       | Ejemplo                         |
| -------- | -------------------------------------------- | ------------------------------- |
| **CWE**  | El **tipo** de defecto, en abstracto         | CWE-79: Cross-site Scripting    |
| **CVE**  | **Un caso concreto** en un producto y versión | CVE-2021-23337 en lodash       |
| **CVSS** | La **gravedad** de ese caso, de 0 a 10       | 7.2 (alta)                      |
| **NVD**  | La **base de datos** donde se consultan los CVE | nvd.nist.gov                 |
| **KEV**  | Los que **ya se explotan**                   | Catálogo de CISA                |

> **Analogía sanitaria.** CWE = la enfermedad («neumonía»); CVE = el caso concreto («la neumonía de este paciente en marzo»); CVSS = la gravedad («leve, moderada, grave»); NVD = el archivo de historias clínicas.

#### 2.1. Cómo se lee una puntuación CVSS

| Puntuación | Gravedad    |
| ---------- | ----------- |
| 0,1 – 3,9  | Baja        |
| 4,0 – 6,9  | Media       |
| 7,0 – 8,9  | Alta        |
| 9,0 – 10,0 | **Crítica** |

La nota no sale de la intuición: resume un **vector de características**, y **el vector dice más que el número**.

| Característica              | Pregunta que responde                                               |
| --------------------------- | ------------------------------------------------------------------- |
| **Vector de ataque**        | ¿Desde internet, desde la red local o hay que estar delante del equipo? |
| **Complejidad**             | ¿Es fácil o hacen falta condiciones raras?                          |
| **Privilegios necesarios**  | ¿Hace falta cuenta? ¿Ser administrador?                             |
| **Interacción del usuario** | ¿Hace falta que la víctima pinche en algo?                          |
| **Impacto**                 | ¿En confidencialidad, integridad, disponibilidad? (por separado)    |

#### 2.2. Priorizar: no todo lo grave es urgente

> **Matiz profesional.** El CVSS mide la **gravedad técnica**, no el **riesgo real** para tu empresa. Una crítica en un servidor no expuesto puede ser menos urgente que una media en la web pública.

| Fuente              | Qué responde                    | Efecto en la prioridad |
| ------------------- | ------------------------------- | ---------------------- |
| **CVSS**            | ¿Cómo de grave sería?           | Ordena                 |
| **KEV** (CISA)      | ¿Se está explotando **ya**?     | **Adelanta todo**: si está ahí, se parchea hoy |
| **EPSS**            | ¿Probabilidad de explotación a 30 días? | Afina          |
| **Contexto propio** | ¿Lo tengo expuesto?             | **Decide**             |

Error frecuente: ordenar solo por CVSS. **Un 7.5 que está en KEV va antes que un 9.1 que no lo está.**

---

### 3. El OWASP Top 10

#### 3.1. Qué es y, sobre todo, qué no es

Es una **lista de concienciación**: los diez grupos de riesgo más relevantes, a partir de datos reales de empresas y una encuesta al sector. Se actualiza cada 3–4 años.

| Sí sirve para                   | No sirve para / no es                                            |
| ------------------------------- | ---------------------------------------------------------------- |
| Hablar con vocabulario común    | Un **estándar de verificación**: no se «cumple» ni se «certifica» (eso es el **ASVS**, UT05) |
| Priorizar por familias          | Una lista de tareas: cumplir las diez no hace segura la app      |
| Formar y concienciar            | Una lista de vulnerabilidades: son **categorías** con cientos de CWE dentro |
| Ordenar un informe              | Una guía de corrección (eso son las **Cheat Sheets** y la WSTG)  |

#### 3.2. Las diez categorías de 2025

| Código       | Nombre                                    | En una frase                                                  | Ejemplo que ya conoces                                  |
| ------------ | ----------------------------------------- | ------------------------------------------------------------- | ------------------------------------------------------- |
| **A01:2025** | Broken Access Control                     | El usuario accede a lo que no le corresponde                  | El `perfil=admin` de la UT01                            |
| **A02:2025** | Security Misconfiguration                 | Mal configurado: valores por defecto, permisos de más, cabeceras ausentes | Servidor sin CSP, contenedor `--privileged` (UT03) |
| **A03:2025** | Software Supply Chain Failures            | El problema entra por lo que usamos: librerías, herramientas, actualizaciones | Librería npm con CVE, CDN comprometida (UT03, SRI) |
| **A04:2025** | Cryptographic Failures                    | Los datos sensibles no están bien protegidos                  | Contraseñas mal guardadas, HTTP en vez de HTTPS         |
| **A05:2025** | Injection                                 | Lo que escribe el usuario se interpreta como instrucciones    | El `innerHTML` de la UT01 (XSS), inyección SQL          |
| **A06:2025** | Insecure Design                           | Mal pensado desde el diseño, no es un fallo de programación   | Recuperar contraseña con una pregunta que sabe medio mundo |
| **A07:2025** | Authentication Failures                   | Se puede suplantar a alguien o entrar sin ser quien se dice   | Contraseñas triviales, intentos sin límite              |
| **A08:2025** | Software or Data Integrity Failures       | No se comprueba que el software o los datos sean auténticos   | Actualizaciones sin firmar, ficheros de terceros sin verificar |
| **A09:2025** | Security Logging and Alerting Failures    | No queda registro ni salta ninguna alerta                     | El `catch {}` vacío de la UT01                          |
| **A10:2025** | Mishandling of Exceptional Conditions     | Ante algo inesperado, el sistema reacciona mal                | El `TypeError` no controlado de la UT02                 |

**Tres categorías que conviene comentar:**

- **A01 — Control de acceso roto.** Número uno desde 2021 y lo que más aparece en auditorías reales. **Se explota sin programar**: basta con cambiar un parámetro.
- **A03 — Cadena de suministro.** La gran novedad de 2025. Antes era «componentes vulnerables»; ahora abarca **todo el proceso** de construir, distribuir y actualizar: librerías, herramientas de compilación y despliegue. El fallo no está en tu código, sino en algo que instalaste sin mirar (bloque 5).
- **A10 — Situaciones excepcionales.** También nueva: el programa encuentra algo inesperado y **se cae, revela información interna o deja pasar la operación**.

Las tres tienen algo en común: **no se descubren leyendo el código deprisa; hay que pensar en el diseño.**

#### 3.3. Equivalencias con el Top 10:2021 (el del libro)

| 2021                                          | 2025                                                   |
| --------------------------------------------- | ------------------------------------------------------ |
| A01 Broken Access Control                     | **A01** (sigue la primera)                             |
| A02 Cryptographic Failures                    | **A04**                                                |
| A03 Injection (incluye XSS)                   | **A05**                                                |
| A04 Insecure Design                           | **A06**                                                |
| A05 Security Misconfiguration                 | **A02** (sube)                                         |
| A06 Vulnerable and Outdated Components        | **A03**, ampliada a toda la cadena de suministro       |
| A07 Identification and Authentication Failures | **A07**, nombre simplificado                          |
| A08 Software and Data Integrity Failures      | **A08**                                                |
| A09 Security Logging and Monitoring Failures  | **A09**, ahora «and **Alerting**»                      |
| A10 SSRF                                      | **Sin categoría propia**: sus casos se reparten        |
| —                                             | **Nuevas:** A03 (cadena de suministro) y A10 (excepciones) |

> **Dato para examen y trabajo:** el **XSS no tiene categoría propia** desde 2021; está dentro de **Injection**. Es un error común buscarlo por separado.

#### 3.4. El Mobile Top 10

En móvil **el atacante tiene la aplicación en su propio dispositivo** y puede abrirla, leerla y modificarla con calma.

| Riesgo típico en móvil                                      | Por qué no aparece igual en web                                   |
| ----------------------------------------------------------- | ----------------------------------------------------------------- |
| Credenciales o claves dentro del paquete                    | Se distribuye un fichero que se analiza entero y sin prisa        |
| Almacenamiento inseguro en el dispositivo                   | El terminal puede perderse, robarse o estar comprometido          |
| Comunicación insegura app ↔ servidor                        | La app puede acabar en una red que controla el atacante           |
| Uso indebido de permisos de la plataforma                   | Cámara, micrófono, ubicación, contactos…                          |
| Manipulación del código y falta de verificación en servidor | El atacante modifica la app y la reinstala                        |

| Web                                     | Móvil                                       | Lo que no cambia                     |
| --------------------------------------- | ------------------------------------------- | ------------------------------------ |
| El código se descarga en cada visita    | El código se instala y se queda             | La decisión se toma **en el servidor** |
| Se corrige y al momento todos lo tienen | La versión vieja sigue en los dispositivos  | El secreto **no viaja al cliente**   |
| Análisis rápido pero efímero            | El atacante lo analiza con calma            | Se valida **siempre al recibir**     |

> **Idea que hay que quedarse:** en web, el cliente es un navegador que el usuario controla; en móvil, **el cliente es un fichero que el atacante posee**. En ambos casos, la comprobación que vale es la del servidor (UT10–11).

---

### 4. Taller guiado paso a paso

> Todo es consulta de fuentes públicas y una aplicación vulnerable **propia, en local**.
> ⚠️ Aplicar estas técnicas a sistemas de terceros es delito (**art. 197 bis del Código Penal**).

#### Paso 1. Levantar Juice Shop

```bash
docker run --rm -p 3000:3000 bkimminich/juice-shop
```

Abrir `http://localhost:3000` (tarda entre 15 y 60 s).

#### Paso 2. Encontrar el marcador de retos (A01)

F12 → _Sources_ → `main.js` → Ctrl+F `score-board` → `http://localhost:3000/#/score-board`.

**Lección: esconder no es proteger.** La ruta viaja en el JavaScript que se envía a todo el mundo.

| Esconder                       | Proteger                               |
| ------------------------------ | -------------------------------------- |
| Quitar el enlace del menú      | Comprobar el permiso **en el servidor** |
| Poner una URL rara             | **En cada petición**                   |
| Ofuscar el nombre              | Con el **rol de la sesión**            |
| Cuesta 0 y protege 0           | Es lo de la UT07                       |

#### Paso 3. Ver una inyección en directo (A05, CWE-79)

En el buscador de la tienda:

```html
<iframe src="javascript:alert('XSS')">
```

`Escribo una etiqueta → la app no la transforma → acaba en el HTML → el navegador la ejecuta`. Es el mismo `innerHTML` de la UT01; se corrige en la UT06.

#### Paso 4. Del aviso al CVE (A03)

```bash
mkdir lab-cve && cd lab-cve
npm init -y
npm install lodash@4.17.15
npm audit                 # paquete, gravedad, descripción, aviso (GHSA) y corrección
npm install lodash@latest # actualizar ES la corrección
npm audit                 # found 0 vulnerabilities
```

Con el CVE del aviso → **nvd.nist.gov** → anotar CVSS, gravedad, CWE y versiones afectadas. Ficha: librería y versión · CVE · CWE · CVSS y gravedad · ¿versión corregida? · categoría (A03).

Camino completo: **aviso → CVE → NVD → CWE → gravedad.**

#### Paso 5. ¿Se está explotando?

Buscar el CVE en el **catálogo KEV de CISA**: si aparece, prioridad máxima. Ampliación: consultar su **EPSS**.

#### Paso 6. Poner nombre a lo ya encontrado

| Defecto                                     | Unidad    | Categoría 2025                 | CWE                 |
| ------------------------------------------- | --------- | ------------------------------ | ------------------- |
| `perfil=admin` en la petición               | UT01      | A01 Control de acceso roto     | CWE-639 / CWE-284   |
| Clave de API en el código del cliente       | UT01      | A02 o A04 (según el caso)      | CWE-798             |
| `innerHTML` con datos del usuario           | UT01/UT02 | A05 Injection                  | CWE-79              |
| Librería con CVE conocido                   | UT02      | A03 Cadena de suministro       | Según el CVE        |
| `catch {}` vacío                            | UT01      | A09 Registro y alerta          | CWE-390             |
| `TypeError` no controlado que tumba la petición | UT02  | A10 Situaciones excepcionales  | CWE-248             |

Se valora **el razonamiento, no la coincidencia exacta**: si dudas entre dos categorías, elige una y justifícala.

---

### 5. De la lista al informe

Un informe de riesgos se escribe **para quien firma el presupuesto**, no con jerga. Cada riesgo lleva **qué puede pasar, qué categoría es y cuánto cuesta corregirlo**. Se prioriza lo que mejor combina **impacto y esfuerzo**: una media que se arregla en una hora puede ir antes que una grave que exige rehacer medio sistema.

| Así NO                                  | Así SÍ                                                              |
| --------------------------------------- | ------------------------------------------------------------------- |
| «XSS reflejado en el parámetro nota»    | «Pueden ejecutar código en el navegador de vuestros clientes»       |
| «Broken access control por IDOR»        | «Cualquiera ve expedientes de otros cambiando un dato de la dirección» |
| «Falta hardening de cabeceras»          | «El navegador no recibe instrucciones de protección»                |

---

### 6. Puntos clave

1. OWASP publica material abierto que el sector usa como **lenguaje común**.
2. **CWE** = tipo de defecto; **CVE** = caso concreto; **CVSS** = gravedad; **NVD** = base de datos donde se consulta.
3. El CVSS mide **gravedad técnica, no urgencia**: para priorizar, **KEV** (se explota ya) y **EPSS** (probabilidad).
4. El Top 10 es **concienciación, no verificación**: no se cumple ni se certifica; para eso está el **ASVS** (UT05).
5. **A01 Control de acceso roto** sigue siendo el número uno, y se explota sin programar.
6. **A03 Cadena de suministro** es la gran novedad de 2025: librerías, herramientas y despliegue.
7. **A10 Situaciones excepcionales** es la otra novedad: reaccionar mal ante lo inesperado también es un riesgo.
8. El **XSS no tiene categoría propia**: está dentro de Injection.
9. En móvil **el atacante posee la aplicación**: los riesgos se desplazan al almacenamiento, los permisos y el paquete.
10. Clasificar bien un hallazgo (**categoría + CWE + gravedad**) convierte una observación en un informe profesional.

---

### Chuleta (Apéndice A)

| Necesito…                               | Voy a…                       |
| --------------------------------------- | ---------------------------- |
| Saber qué tipo de defecto es            | CWE (cwe.mitre.org)          |
| Ver si mi librería tiene fallos conocidos | `npm audit`, OSV, NVD      |
| Saber cómo de grave es                  | CVSS en la NVD               |
| Saber si es urgente                     | Catálogo KEV de CISA (y EPSS) |
| Saber cómo se corrige                   | OWASP Cheat Sheet Series     |
| Saber cómo se prueba                    | OWASP WSTG                   |
| Saber qué hay que verificar             | OWASP ASVS (UT05)            |

---

### Glosario

| Término   | Significado                                                        |
| --------- | ------------------------------------------------------------------ |
| **OWASP** | Fundación que publica material abierto de seguridad en aplicaciones |
| **CWE**   | Catálogo de tipos de defecto de software                           |
| **CVE**   | Identificador único de una vulnerabilidad concreta en un producto  |
| **CVSS**  | Puntuación de gravedad de 0 a 10                                   |
| **NVD**   | Base de datos nacional de vulnerabilidades (NIST)                  |
| **KEV**   | Lista de vulnerabilidades explotadas de forma conocida (CISA)      |
| **EPSS**  | Probabilidad estimada de que una vulnerabilidad se explote pronto  |
| **ASVS**  | Estándar OWASP de requisitos de seguridad verificables             |
| **SSRF**  | Ataque en que el servidor hace peticiones en nombre del atacante   |
| **IDOR**  | Acceso a objetos de otros cambiando un identificador (caso de A01) |

---

### Conexiones con otros temas y asignaturas

| Apartado                              | Conecta con                                                       | Relación                                                                          |
| ------------------------------------- | ----------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| 3.2 (todas las categorías)            | PPS 1, 2, 3                                                       | Cada defecto del bloque 1 recibe ahora categoría y CWE                            |
| 2 (CVE, CVSS, NVD, KEV)               | Bastionado 9 (parches y CVE)                                      | El mismo vocabulario decide qué se parchea primero                                |
| 2.2 (priorizar por exposición)        | Bastionado 1 (análisis de riesgos) · Incidentes 3                 | CVSS es gravedad técnica; el riesgo depende del contexto y la exposición          |
| 3.2 A03 / A08 (cadena de suministro)  | PPS 3 (SRI) · Bastionado 9 · Incidentes 3                         | Confiar en terceros solo con verificación                                         |
| 3.2 A02 (configuración)               | Bastionado 3, 4, 7                                                | Hardening de SO, servicios y contenedores evita esta categoría                    |
| 3.2 A04 / A07 (cripto, autenticación) | Hacking Ético 1 (cracking) · Bastionado 5 (IAM)                   | Contraseñas mal guardadas o triviales: lo que explota el cracking                 |
| 3.2 A09 (registro y alerta)           | Bastionado 8 (logs) · Incidentes 4 (SIEM) · Forense 1             | Sin registro no hay detección ni evidencias                                       |
| 3.2 A01 / A05 · 4 (Juice Shop)        | Hacking Ético (explotación web) · Hacking Ético 3 (código del cliente) | Ataque ↔ defensa: lo que busca el atacante, nombrado como lo nombra el defensor |
| 4 paso 4 (`npm audit` → CVE)          | Hacking Ético 4 (versiones con Nmap)                              | La versión que revela el fingerprinting se cruza con la NVD                       |
| 1.3 (CCN-CERT, INCIBE-CERT)           | Incidentes 4 (OSINT, avisos) · Normativa                          | Fuentes oficiales españolas de avisos y guías                                     |
| 4 (art. 197 bis CP)                   | Normativa                                                         | Practicar solo en local: la frontera legal del hacking                            |
| 1.2 (ASVS, WSTG)                      | PPS 2 (pruebas) · PPS (UT05)                                      | Del riesgo al requisito verificable y a la prueba                                 |

---

### Para ampliar

- **OWASP Top 10:2025** — https://top10.owasp.org/2025/
- **OWASP Mobile Top 10 y MASVS** — https://owasp.org/www-project-mobile-top-10/
- **NVD** (nvd.nist.gov) · **CWE** (cwe.mitre.org) · **KEV** (CISA)
- **OWASP Juice Shop** — https://owasp.org/www-project-juice-shop/
- **INCIBE-CERT** y **CCN-CERT** (avisos y guías en español)
- Romero Ternero et al., _Puesta en producción segura_ (Paraninfo): obra de referencia del módulo.
