Práctica guiada de DVWA

Kali Linux · DAM y DAW · Introducción posterior a ZAP y Nessus

| **OBJETIVO**  Realizar juntos diez pruebas en DVWA: observar la función normal, cambiar una entrada, verificar el efecto y explicar una corrección. La aplicación se instala con el paquete de Kali. |
| --- |
**Duración orientativa:** 4–5 horas para DVWA y 60–90 minutos para las demostraciones de ZAP y Nessus, según el ritmo de la clase.

**Entrega:** Una ficha por prueba con entrada, resultado, causa y prevención. Trabajaremos únicamente en una instancia local de laboratorio.
# 1. Preparación del laboratorio en Kali Linux


| **RUTA DE CLASE**  Kali → paquete DVWA → 10 pruebas guiadas → demostración de ZAP → demostración de Nessus. |
| --- |
1.  Abre una terminal en Kali. Instala el paquete DVWA del repositorio de Kali si aún no está instalado:

`sudo apt update` `sudo apt install -y dvwa`

2.  Arranca la aplicación con el comando incluido en el paquete. Espera al mensaje que indica la URL local:

`dvwa-start`

3.  En Firefox de Kali, abre http://127.0.0.1:42001. Si aparece «Setup DVWA», pulsa «Create / Reset Database». Entra con admin / password y selecciona «DVWA Security» → «Low».

4.  Comprueba que el menú muestra XSS (Reflected), SQL Injection y File Upload. Así confirmas que la instalación está lista para la sesión.

| **SI ALGO FALLA**  Espera unos segundos y recarga Firefox. Comprueba que dvwa-start mostró la URL 127.0.0.1:42001. Al terminar la clase, usa dvwa-stop para detener la aplicación. |
| --- |


| **ANTES DE CADA PRUEBA**  Comprueba Low. Abre F12 para ver URL, peticiones y consola. Pulsa «View Source» en DVWA para relacionar el resultado con el código. Guarda una captura sin datos personales. |
| --- |


| **Bloque** | **Pruebas que se realizan** | **Tiempo** |
| --- | --- | --- |
| A · Entradas | 01 XSS reflejado · 02 XSS almacenado · 04 SQLi · 05 SQLi ciega · 06 comandos | 2 h 10 min |
| B · Archivos | 07 inclusión · 08 subida · 10 CSP | 1 h 10 min |
| C · Acceso | 11 fuerza bruta · 12 CSRF | 45 min |
| Cierre | ZAP · Nessus · síntesis | 60–90 min |
# 2. Registro común de cada prueba
En cada estación, completa cuatro frases: «La entrada que controlé fue…», «Observé…», «El código confía en…» y «Lo corregiría con…». Las capturas muestran el antes y el después. Una alerta o un escáner no sustituyen la explicación del fallo.
# 3. Estaciones guiadas de DVWA
Sigue el orden indicado. La numeración conserva el número original para que puedas localizar cada prueba en otros materiales. Todas se hacen en Low. En Kali, Firefox muestra F12 → Red para las peticiones y F12 → Consola para errores de JavaScript.
## 01. XSS reflejado


| **OBSERVA**  La entrada de la URL acaba en el HTML de la misma respuesta. |
| --- |


| **01** | Abre «XSS (Reflected)». Escribe Gabi y envía; observa el saludo y el parámetro name en la URL. |
| --- | --- |
| **02** | Sustituye el nombre por <script>alert("DVWA")</script> y envía. Si el navegador no ejecuta la etiqueta, prueba <img src=x onerror=alert("DVWA")>. |
| **03** | Comprueba que aparece una alerta solo al repetir esa petición. Abre «View Source» y localiza dónde se concatena name sin codificar. |


| **DEBERÍA OCURRIR**  Se ejecuta JavaScript en la respuesta a una URL manipulada. |
| --- |


| **CÓMO SE CORRIGE**  Codificar la salida según el contexto HTML y validar la entrada. |
| --- |
Ruta: /vulnerabilities/xss_r/  ·  Evidencia: entrada + resultado + causa.
## 02. XSS almacenado


| **OBSERVA**  Una entrada persistida se muestra a visitas posteriores. |
| --- |


| **01** | Abre «XSS (Stored)» y publica una entrada normal en el libro de visitas. |
| --- | --- |
| **02** | En el campo Message, escribe <script>alert("DVWA")</script> y firma con un nombre de prueba. Envía. |
| **03** | Recarga la página: la alerta vuelve sin reenviar el formulario. Contrasta «View Source» y distingue el almacenamiento de la salida HTML. |


| **DEBERÍA OCURRIR**  La carga persiste y se ejecuta en visitas posteriores. |
| --- |


| **CÓMO SE CORRIGE**  Codificar al mostrar; validar longitud y contenido sin confiar solo en el filtrado de entrada. |
| --- |
Ruta: /vulnerabilities/xss_s/  ·  Evidencia: entrada + resultado + causa.
## 04. Inyección SQL


| **OBSERVA**  La entrada altera una consulta SQL del servidor. |
| --- |


| **01** | Abre «SQL Injection». Introduce 1 y anota cuántas personas aparecen. |
| --- | --- |
| **02** | Introduce la cadena de laboratorio: 1' OR '1'='1 y envía. Compara el número de resultados. |
| **03** | En «View Source», identifica la concatenación de id dentro de SELECT. Explica por qué el OR cambia el filtro. |


| **DEBERÍA OCURRIR**  Una consulta devuelve más filas de las previstas. |
| --- |


| **CÓMO SE CORRIGE**  Usar consultas preparadas con parámetros; no construir SQL concatenando entradas. |
| --- |
Ruta: /vulnerabilities/sqli/  ·  Evidencia: entrada + resultado + causa.
## 05. Inyección SQL ciega


| **OBSERVA**  La respuesta solo revela si una condición es verdadera o falsa. |
| --- |


| **01** | Abre «SQL Injection (Blind)» y consulta el identificador 1. |
| --- | --- |
| **02** | Prueba 1' AND '1'='1 y después 1' AND '1'='2. |
| **03** | Compara «exists» y «missing». Anota por qué no hace falta ver filas para inferir información. |


| **DEBERÍA OCURRIR**  Cambian el mensaje o el estado HTTP según la condición. |
| --- |


| **CÓMO SE CORRIGE**  Consultas preparadas y respuestas que no filtren detalles internos. |
| --- |
Ruta: /vulnerabilities/sqli_blind/  ·  Evidencia: entrada + resultado + causa.
## 06. Inyección de comandos


| **OBSERVA**  Una entrada termina dentro de un comando del sistema. |
| --- |


| **01** | Abre «Command Injection» e introduce 127.0.0.1; observa la salida normal de ping. |
| --- | --- |
| **02** | En Kali Linux, prueba 127.0.0.1; echo DVWA_CLASE y envía. |
| **03** | Localiza el marcador DVWA_CLASE en la salida. En «View Source», busca la concatenación que llega a shell_exec. |


| **DEBERÍA OCURRIR**  Aparece una salida adicional que no pertenece a ping. |
| --- |


| **CÓMO SE CORRIGE**  Evitar shell cuando exista una API; si es imprescindible, usar argumentos separados y lista permitida. |
| --- |
Ruta: /vulnerabilities/exec/  ·  Evidencia: entrada + resultado + causa.
## 07. Inclusión de archivos


| **OBSERVA**  El parámetro page selecciona una ruta de archivo. |
| --- |


| **01** | Abre «File Inclusion» y pulsa una de las páginas incluidas. Observa page= en la URL. |
| --- | --- |
| **02** | En Kali Linux, prueba ?page=../../../../etc/hostname al final de /vulnerabilities/fi/. |
| **03** | Anota si se muestra el contenido del archivo. Si la ruta no funciona en tu imagen, observa «View Source» y usa el botón Help para identificar la ruta real. |


| **DEBERÍA OCURRIR**  Una ruta elegida por el usuario llega a include. |
| --- |


| **CÓMO SE CORRIGE**  Seleccionar páginas mediante identificadores cerrados, nunca aceptar rutas arbitrarias. |
| --- |
Ruta: /vulnerabilities/fi/  ·  Evidencia: entrada + resultado + causa.
## 08. Subida de archivos


| **OBSERVA**  El servidor guarda un fichero recibido sin validarlo. |
| --- |


| **01** | Crea un archivo prueba.txt con el texto DVWA laboratorio. Abre «File Upload» y súbelo. |
| --- | --- |
| **02** | Observa la ruta indicada en el mensaje y abre http://127.0.0.1:42001/hackable/uploads/prueba.txt. |
| **03** | Como preparación para CSP, crea también prueba.js con alert("DVWA laboratorio"); y súbelo. No utilices scripts de acceso remoto ni ficheros del equipo con datos reales. |


| **DEBERÍA OCURRIR**  La aplicación admite tipos que no son imágenes y los sirve desde una ruta pública. |
| --- |


| **CÓMO SE CORRIGE**  Lista de extensiones y MIME permitidos; renombrar; almacenar fuera del directorio web; desactivar ejecución. |
| --- |
Ruta: /vulnerabilities/upload/  ·  Evidencia: entrada + resultado + causa.
## 10. Política CSP débil


| **OBSERVA**  Una política permite cargar scripts de orígenes demasiado amplios. |
| --- |


| **01** | Abre «CSP Bypass» y F12 → Red. Recarga y lee la cabecera Content-Security-Policy, en particular script-src. |
| --- | --- |
| **02** | Usa el archivo prueba.js subido en la estación 08. En el campo Include, introduce http://127.0.0.1:42001/hackable/uploads/prueba.js y pulsa Include. |
| **03** | Observa si se ejecuta la alerta. Si el navegador la bloquea por tipo MIME o cabeceras, anota el mensaje de Consola y explica que el resultado depende también de cómo se sirve el archivo. |


| **DEBERÍA OCURRIR**  Una fuente admitida por la política entrega código no confiable. |
| --- |


| **CÓMO SE CORRIGE**  CSP restrictiva con nonce o hash; no servir subidas en el mismo origen ejecutable. |
| --- |
Ruta: /vulnerabilities/csp/  ·  Evidencia: entrada + resultado + causa.
## 11. Fuerza bruta


| **OBSERVA**  Un acceso admite intentos repetidos sin control visible. |
| --- |


| **01** | Abre «Brute Force». Prueba admin con una contraseña incorrecta y anota el mensaje. |
| --- | --- |
| **02** | Haz solo tres intentos manuales en la instalación local; en el último usa la contraseña de demostración password. |
| **03** | Observa en F12 → Red si usuario y contraseña viajan en la URL y si aparece un retraso o bloqueo tras fallos. |


| **DEBERÍA OCURRIR**  El formulario acepta intentos sucesivos y en Low usa GET. |
| --- |


| **CÓMO SE CORRIGE**  Limitar intentos, registrar abusos, MFA cuando proceda y no transmitir contraseñas en la URL. |
| --- |
Ruta: /vulnerabilities/brute/  ·  Evidencia: entrada + resultado + causa.
## 12. CSRF


| **OBSERVA**  Una petición autenticada cambia el estado sin verificar su origen. |
| --- |


| **01** | Abre «CSRF» y observa el formulario de cambio de contraseña. No uses una contraseña personal. |
| --- | --- |
| **02** | Con una cuenta de laboratorio, cambia la contraseña a Clase1234 y observa password_new y password_conf en la URL. |
| **03** | Busca en «View Source» si hay un token CSRF o una comprobación de la contraseña actual. Después vuelve a «Setup DVWA» → «Create / Reset Database» para restaurar las cuentas de prueba. |


| **DEBERÍA OCURRIR**  La URL basta para realizar un cambio mientras la sesión está iniciada. |
| --- |


| **CÓMO SE CORRIGE**  Token CSRF, SameSite adecuado y confirmación de credencial para cambios sensibles. |
| --- |
Ruta: /vulnerabilities/csrf/  ·  Evidencia: entrada + resultado + causa.
# 4. Comparación de niveles
Para cada familia de fallos, elige una estación y repítela en Medium e Impossible. No esperes que el mismo texto funcione en todas: el objetivo es comparar qué control se añadió, dónde se aplica y si el servidor sigue confiando en el cliente.

| **Nivel** | **Pregunta para el grupo** |
| --- | --- |
| Low | ¿Qué dato controla el usuario y dónde se usa sin protección? |
| Medium | ¿Qué protección parcial se añadió? ¿Valida la causa o solo un patrón concreto? |
| Impossible | ¿Qué comprobación del servidor o diseño elimina la causa? |
# 5. Demostración docente de ZAP
ZAP es un proxy de pruebas para aplicaciones web. Su exploración manual registra peticiones y sus alertas pasivas ayudan a revisar cabeceras y respuestas. El análisis activo envía pruebas al objetivo: aquí solo se usa contra la instancia local de DVWA.

1.  En Kali, abre ZAP desde el menú de aplicaciones o con zaproxy. Elige una sesión temporal. En «Quick Start» → «Manual Explore», lanza el navegador configurado por ZAP.

2.  En ese navegador visita http://127.0.0.1:42001, inicia sesión y abre dos estaciones: XSS Reflected y SQL Injection. En ZAP, selecciona «Sites» y «History» para localizar sus peticiones.

3.  Elige una petición y señala método, URL, parámetros, código de respuesta y cookies. Después abre «Alerts» y distingue una alerta pasiva de una vulnerabilidad demostrada manualmente.

4.  Solo si queda tiempo, usa «Automated Scan» con la URL local y explica que enviará peticiones activas. No presentes sus hallazgos como concluyentes: compara una alerta con la evidencia manual y el código de DVWA.

**Pregunta de cierre:** ¿Qué fallos de lógica pueden pasar desapercibidos para un escáner automático?
# 6. Demostración docente de Nessus
Nessus se orienta al descubrimiento de activos, servicios y vulnerabilidades de host o red. No sustituye una revisión de lógica web como la de DVWA. La interfaz y las plantillas disponibles dependen de la edición y la licencia del centro.

1.  Abre la consola de Nessus instalada y activada en Kali. En «New Scan», elige «Basic Network Scan» o una plantilla equivalente de descubrimiento.

2.  En «Targets», introduce únicamente 127.0.0.1 si Nessus y DVWA están en este mismo Kali. Comprueba que DVWA responde en el puerto 42001 y, en las opciones de descubrimiento de puertos, incluye 42001.

3.  Ejecuta el análisis y enseña «Hosts», «Ports» y los hallazgos. Identifica el servicio web y contrasta lo que ve Nessus con la inyección SQL observada a mano. Si el servicio no aparece, revisa conectividad y alcance antes de interpretar el resultado.

**Conclusión para el grupo:** ZAP observa peticiones web; Nessus ve servicios y exposición de la máquina. Ninguno prueba por sí solo que el control de acceso de una función sea correcto.
# 7. Entrega y comprobación final


| **N.º** | **Vulnerabilidad** | **Entrada / prueba** | **Resultado** | **Causa y corrección** |
| --- | --- | --- | --- | --- |
| 01 | XSS reflejado |  |  |  |
| 02 | XSS almacenado |  |  |  |
| 04 | Inyección SQL |  |  |  |
| 05 | Inyección SQL ciega |  |  |  |
| 06 | Inyección de comandos |  |  |  |
| 07 | Inclusión de archivos |  |  |  |
| 08 | Subida de archivos |  |  |  |
| 10 | Política CSP débil |  |  |  |
| 11 | Fuerza bruta |  |  |  |
| 12 | CSRF |  |  |  |
Criterio sencillo de corrección: 1 punto por explicar la entrada, 1 por aportar una observación reproducible, 1 por localizar la confianza indebida y 1 por proponer una corrección concreta.

Al terminar: restaura la base de datos si se cambiaron contraseñas; ejecuta dvwa-stop; conserva solo las capturas necesarias para la evaluación. No reutilices contraseñas ni datos reales en DVWA.
# Fuentes y alcance
Guía preparada para la versión oficial de DVWA consultada en diciembre de 2026 y adaptada a Kali Linux. Verifica los nombres del menú y el comportamiento en la instalación que proyectes.

[Paquete oficial DVWA de Kali y comandos dvwa-start/dvwa-stop](https://www.kali.org/tools/dvwa/)

[Repositorio oficial de DVWA](https://github.com/digininja/DVWA)

[Árbol oficial de vulnerabilidades de DVWA](https://github.com/digininja/DVWA/tree/master/vulnerabilities)

[Guía oficial de inicio de ZAP](https://www.zaproxy.org/docs/desktop/start/)

[Guía oficial de Nessus](https://docs.tenable.com/nessus/Content/GetStarted.htm)
