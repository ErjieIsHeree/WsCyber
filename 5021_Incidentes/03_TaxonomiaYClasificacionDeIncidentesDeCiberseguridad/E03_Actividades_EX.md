# Tema 03. Taxonomía y clasificación de incidentes de ciberseguridad

_Módulo 5021. Incidentes de Ciberseguridad_
_Hecho por Erjie Xia_
_4 de diciembre de 2026_

## Actividad 01. Clasificar con la taxonomía oficial

| Caso                                                         | Clase                         | Tipo                                            | Justificación                                                                                                                      |
| ------------------------------------------------------------ | ----------------------------- | ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| (a) Un servidor propio envía spam de forma masiva            | Contenido abusivo + Intrusión | Spam + Compromiso de sistema                    | Un servidor propio no envía spam por sí solo: alguien lo controla (intrusión) y lo usa para el envío masivo (contenido abusivo)    |
| (b) Un equipo contacta cada hora con un dominio de C2        | Contenido dañino              | Sistema infectado + Servidor de mando y control | Las conexiones periódicas a un servidor de mando y control indican que el equipo está infectado y bajo control remoto del atacante |
| (c) Escaneo de puertos desde una IP externa                  | Obtención de información      | Escaneo de redes                                | El atacante solo recopila información sobre los servicios expuestos; todavía no intenta aprovecharlos                              |
| (d) Intentos repetidos de explotar una vulnerabilidad en web | Intento de intrusión          | Explotación de vulnerabilidades                 | Hay intentos de explotación, pero no consta que ninguno haya tenido éxito                                                          |
| (e) Acceso al correo del director desde otro país            | Intrusión                     | Compromiso de cuenta                            | Alguien entra con las credenciales válidas del director desde una ubicación inusual: la cuenta está en manos de un tercero         |
| (f) La tienda en línea cae por un DDoS                       | Disponibilidad                | DDoS                                            | Una avalancha de tráfico malicioso deja la tienda inaccesible para los clientes legítimos                                          |
| (g) Aparecen en un foro datos de clientes                    | Compromiso de la información  | Acceso no autorizado a la información           | Los datos ya han salido de la organización sin autorización y están al alcance de cualquiera                                       |
| (h) Web falsa con la imagen de la empresa capta credenciales | Fraude                        | Suplantación                                    | Se suplanta la imagen de la empresa para engañar a las víctimas y robarles las credenciales (phishing)                             |

### Evolución hacia clases más graves

- **(a)** Si un atacante controla el servidor, el spam es solo el principio: puede usarlo para distribuir **phishing o malware** (Fraude, Contenido dañino) o como punto de partida para moverse por la red (**Compromiso de la información**). Además, el envío masivo acaba metiendo la IP y el dominio en listas negras, y el correo legítimo de la empresa deja de llegar (**Disponibilidad**).
- **(b)** El canal de C2 es lo que permite al atacante actuar: con él puede moverse lateralmente, robar datos (**Compromiso de la información**) o desplegar un ransomware (**Disponibilidad**). Es el mismo camino que sigue el caso de la Actividad 2.
- **(c)** Aunque por sí solo es inofensivo, el escaneo es la fase de reconocimiento de la Kill Chain: si encuentra servicios vulnerables o mal bastionados, el siguiente paso es un **Intento de intrusión** y, si tiene éxito, una **Intrusión**.
- **(d)** Basta con que uno de los intentos funcione para que pase a **Intrusión** (compromiso de la aplicación) y, si la web tiene acceso a la base de datos, a **Compromiso de la información**.
- **(e)** Desde la cuenta del director, el atacante puede lanzar un **fraude del CEO** contra la propia plantilla o contra proveedores (**Fraude**) y leer correos confidenciales (**Compromiso de la información**).
- **(f)** El DDoS se usa a veces como **cortina de humo**: mientras el equipo atiende la caída, se produce una **Intrusión** que pasa desapercibida. También puede venir acompañado de extorsión ("pagad o seguimos").
- **(g)** Los datos publicados permiten lanzar **phishing muy creíble** contra esos clientes (**Fraude**). Además, la filtración implica que antes hubo una **Intrusión** que todavía hay que localizar y cerrar.
- **(h)** Es la cadena del §6 de los apuntes: cada credencial captada puede convertirse en una cuenta comprometida (**Intrusión**) y, desde ella, en acceso a datos (**Compromiso de la información**).

## Actividad 02. La cadena de un ataque

Una empleada de contabilidad recibe un correo con una supuesta factura en un fichero comprimido. Al abrirlo se ejecuta un programa que descarga un segundo componente. Durante nueve días el equipo se conecta cada noche a un servidor externo. El décimo día, los servidores de ficheros amanecen cifrados y aparece una nota de rescate; el grupo afirma tener 80 GB de documentos.

| Fase                          | Qué ocurrió                                                          | Rastro (y fuente)                                 | Control                                                                                                                                                                                        |
| ----------------------------- | -------------------------------------------------------------------- | ------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. Reconocimiento             | El atacante obtuvo el correo de la empleada mediante footprinting    | N/A                                               | Reducir la información pública: alias genéricos (`facturas@`) en lugar de correos personales y limpieza de metadatos en los documentos publicados                                              |
| 2. Preparación                | El atacante estudió la forma de acercarse a la empleada en un correo | Ordenador del atacante                            | Ciberinteligencia: seguir las campañas activas y sus indicadores de compromiso (dominios, ficheros) para bloquearlos antes de que lleguen                                                      |
| 3. Distribución               | La empleada recibe una factura en un fichero comprimido              | Logs de la pasarela de correo                     | Pasarela de correo con políticas estrictas: cuarentena de comprimidos con contraseña, bloqueo de extensiones peligrosas y análisis en _sandbox_                                                |
| 4. Explotación                | La empleada abre el comprimido                                       | Registrada en el EDR                              | Concienciación de la plantilla (plan de prevención del tema 2): una factura inesperada dentro de un comprimido se reporta, no se abre                                                          |
| 5. Instalación                | El comprimido descarga un segundo componente                         | Registrada en el EDR                              | Control de aplicaciones (solo se ejecuta software autorizado) y EDR, que detecta y bloquea la descarga del segundo componente y su persistencia; sin permisos de administrador para la usuaria |
| 6. Mando y control            | El equipo se conecta cada noche a un servidor externo                | firewall y DNS                                    | Filtrado de salida y DNS para bloquear destinos desconocidos; IDS y SIEM para detectar la conexión periódica nocturna                                                                          |
| 7. Acciones sobre el objetivo | El atacante ejecuta un ransomware                                    | tráfico de salida y logs del servidor de ficheros | Segmentación de la red, copias de seguridad desconectadas (3-2-1) y detección de exfiltración (80 GB de salida no pasan desapercibidos)                                                        |

### Punto más barato para cortar el ataque

Durante la fase de la distribución + explotación. Con un correo que cumpla estrictas políticas ante ficheros y empleados concienciados ante el phising, el riesgo disminuiría mucho.

### Tipo de ransomware y límite de las copias

Es un ransomware de cifrado, aunque se logre recuperar los datos, estos ya están comprometidos y el atacante podría divulgarlos.

## Actividad 03. Peligrosidad, impacto y prioridad

| Incidente                                          | Peligrosidad | Impacto     | ¿Activo? | ¿Propaga? | ¿Datos personales? |
| -------------------------------------------------- | ------------ | ----------- | -------- | --------- | ------------------ |
| (1) Portátil con malware en cuarentena             | Alto         | Bajo        | No       | No        | No                 |
| (2) Correo de RR. HH. enviando phishing            | Muy alto     | Crítico     | Sí       | Sí        | Sí                 |
| (3) Servidor de pruebas con vulnerabilidad crítica | Crítico      | Sin impacto | No       | No        | No                 |

### Orden de atención y criterio

1. Correo de RR. HH.: Cada correo enviado es un intento más de fraude, cuanto antes se solucione menos afectados habrá.
2. Portátil con malware: El portátil infectado afecta al trabajo de su usuario, pero al estar en cuarentena el peligro no aumentará.
3. Servidor de pruebas: Es un servidor de pruebas que no contiene información ni servicios que afecten a la continuidad. Puede esperar a ser solucionado.

### Primera acción en cada uno

1. Comprobar como se introdujo el malware para cerciorar que no existan otros portátiles infectados
2. Bloquear la cuenta, cerrar sus sesiones, cambiar la contraseña, revisar las reglas de reenvío y borrar el phishing de los buzones.
3. Desconectar el servidor de internet

### ¿Cuál obliga a notificar y a quién?

Fraude desde el correo de RR. HH.:

- La plantilla de empleados de la empresa.
- El responsable de seguridad, dirección y DPD; de esta forma decidir y coordinar las acciones necesarias (notificar de brechas de información, aviso a la AEPD en 72 horas. También al INCIBE-CERT si aplica)
