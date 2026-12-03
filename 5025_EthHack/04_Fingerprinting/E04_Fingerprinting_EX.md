# Fingerprinting con NMAP

> **Entorno:** Kali Linux (`KALI_IP = 192.168.100.10`) y Metasploitable2 (`META_IP = 192.168.100.20`) en una red interna de VirtualBox aislada (192.168.100.0/24).
> Variables usadas en los comandos: `N=192.168.100.0/24` y `MIP=192.168.100.20`.
> Las salidas de Nmap están en `metasploitable2/nmap_meta/` y las capturas de Wireshark en `metasploitable2/Wire_meta/`.

## 1. FASE BÁSICA – Descubrimiento y Reconocimiento

### 1.1 Ejercicio 1 – Ping Scan (host up/down)

`sudo nmap -n -sn --disable-arp-ping $N`

> La opción -n sirve para desactivar rDNS que usa nmap por defecto, al no existir servidor DNS nmap falla, por lo que es necesario desactivarlo.

📸 **Captura de pantalla:** salida de Nmap en la terminal (`nmap_meta/01_sn.txt`).

**¿Qué indica Nmap en su salida?**

Tras el escaneo de la network 192.168.100.0/24 nmap muestra que hay dos hosts activos. El propio de kali (192.168.100.10) y el de metasploitable2 (192.168.100.20): `256 IP addresses (2 hosts up) scanned in 26.65 seconds`.

**¿Qué tramas ves para un host que está "up"?**

Para los hosts que están "up" se les envía únicamente un ICMP Echo request, debido a que este ya estaba en el cache de ARP, entonces la IP responde con un ICMP Echo reply.
Posteriormente aparecen más requests ICMP, pero estos se usan para verificar que los demás IPs no responden debido a que estén filtrados o apagado y no porque la red esté saturada.
*Cabe destacar que el comportamiento común de un nmap -sn es enviar muchas tramas ICMP a cada posible host de una red, pero en esta práctica ambas máquinas se encuentran en una misma network aislada de internet por motivos de seguridad, por ello al realizar esta petición se ven más tramas ARP que ICMP*

En la captura hay 3694 tramas, de las cuales 3668 son ARP y solo 22 ICMP y 4 TCP. Aunque se use `--disable-arp-ping`, para poder mandar cualquier paquete IP dentro de la LAN el kernel necesita la MAC de destino, así que se lanza un `ARP Who has 192.168.100.X?` para cada IP del rango; solo 192.168.100.20 contesta (`192.168.100.20 is at 08:00:27:9f:55:f5`).
Las sondas completas de host discovery de Nmap con privilegios son: ICMP Echo Request, TCP SYN al 443, TCP ACK al 80 e ICMP Timestamp Request (se ven, por ejemplo, contra la dirección de broadcast 192.168.100.255). Para el host .20 basta la primera (Echo Request → Echo Reply), por lo que Nmap ya no envía el resto.

📸 **Captura Wireshark** (`Wire_meta/01_ping_scan.pcapng`):
- Tramas ARP: `arp`
- ARP del host vivo (pregunta + respuesta): `arp.dst.proto_ipv4 == 192.168.100.20 || arp.src.proto_ipv4 == 192.168.100.20`
- Echo Request / Echo Reply del host vivo: `icmp && ip.addr == 192.168.100.20`
  (solo peticiones: `icmp.type == 8`; solo respuestas: `icmp.type == 0`)
- Resto de sondas de descubrimiento (TCP 443/80, Timestamp): `ip.src == 192.168.100.10 && (tcp || icmp.type == 13)`

### 1.2  Ejercicio 2 – Escaneo TCP HALF CONNECT

`sudo nmap -n -sS $MIP`

📸 **Captura de pantalla:** salida de Nmap en la terminal (`nmap_meta/02_sS.txt`).

El escaneo SYN (half-open) envía solo un SYN a cada puerto y nunca completa el three-way handshake. Resultado: **23 puertos abiertos** y **977 cerrados** (`Not shown: 977 closed tcp ports (reset)`), escaneo hecho en 0.34 s.

Puertos seleccionados (comprobados en `Wire_meta/02_tcp_basico.pcapng`):

| Puerto | Estado | Secuencia observada |
|---|---|---|
| 21/tcp (ftp) | Abierto | `39691 → 21 [SYN]` → `21 → 39691 [SYN, ACK]` → `39691 → 21 [RST]` |
| 22/tcp (ssh) | Abierto | `39691 → 22 [SYN]` → `22 → 39691 [SYN, ACK]` → `39691 → 22 [RST]` |
| 443/tcp (https) | Cerrado | `39691 → 443 [SYN]` → `443 → 39691 [RST, ACK]` |
| 3389/tcp (rdp) | Cerrado | `39691 → 3389 [SYN]` → `3389 → 39691 [RST, ACK]` |

- **Puerto abierto:** SYN → SYN-ACK → RST. Kali manda el RST en lugar del ACK final, así la conexión nunca llega a establecerse y el servicio no suele registrarla en sus logs.
- **Puerto cerrado:** SYN → RST-ACK. El propio sistema operativo de la víctima rechaza la conexión.

📸 **Capturas Wireshark** (`Wire_meta/02_tcp_basico.pcapng`):
- Puerto abierto 21: `ip.addr == 192.168.100.20 && tcp.port == 21`
- Puerto abierto 22: `ip.addr == 192.168.100.20 && tcp.port == 22`
- Puerto cerrado 443: `ip.addr == 192.168.100.20 && tcp.port == 443`
- Puerto cerrado 3389: `ip.addr == 192.168.100.20 && tcp.port == 3389`
- (Opcional, los cuatro en una sola captura: `tcp.port in {21, 22, 443, 3389}`)
- (Opcional, todos los SYN-ACK = todos los puertos abiertos: `tcp.flags.syn == 1 && tcp.flags.ack == 1`)

### 1.3 Ejercicio 3 – Detección de servicios y sistema operativo

`sudo nmap -n -sV -O $MIP`

📸 **Captura de pantalla:** salida de Nmap en la terminal (`nmap_meta/03_sV-O.txt`).

> ⚠️ El fichero `03_sV-O.txt` muestra que realmente se ejecutó `nmap -n -O -oN 03_sV-O.txt 192.168.100.20` (sin `-sV`), por eso no aparece la columna VERSION. Las versiones se han tomado del escaneo `06_all_ports_sV.txt` (`-p- -sS -sV`). Si se quiere una captura limpia de este ejercicio conviene repetir el comando con `-sV -O`.

**Sistema operativo:** Nmap no da una coincidencia exacta (`No exact OS matches for host`), pero la huella TCP/IP (TTL = 64 → `T=40` en hexadecimal, ventana `16A0`, opciones TCP `M5B4ST11NW7`) corresponde a un **kernel Linux 2.6.x**, a 1 salto de red. La detección de servicios lo confirma: `OSs: Unix, Linux; CPE: cpe:/o:linux:linux_kernel`, y el SMB indica `Unix (Samba 3.0.20-Debian)` sobre Ubuntu 8.04.

**Servicios de interés para la fase de explotación:**

| Puerto | Servicio / versión | Motivo |
|---|---|---|
| 21/tcp | **vsftpd 2.3.4** | Versión con backdoor (CVE-2011-2523): un usuario que termine en `:)` abre una shell de root en el puerto 6200. Además permite login anónimo. |
| 139,445/tcp | **Samba smbd 3.0.20-Debian** | Vulnerable a *usermap_script* (CVE-2007-2447): ejecución remota de comandos sin autenticación. |
| 6667/tcp | **UnrealIRCd** (3.2.8.1) | Versión con backdoor (CVE-2010-2075): ejecución remota de comandos. |

Otros servicios destacables: `1524/tcp bindshell (Metasploitable root shell)` que da una shell de root directa, `3632/tcp distccd v1` (CVE-2004-2687), `2121/tcp ProFTPD 1.3.1`, `3306 MySQL 5.0.51a` y `5432 PostgreSQL 8.3`.

📸 **Captura de pantalla:** líneas de esos puertos/servicios en la salida de Nmap.

📸 **Captura Wireshark** (`Wire_meta/03_sV-O.pcapng`, opcional):
- Sondas de detección de SO (ICMP, UDP y TCP con flags raras como SYN+FIN, NULL o URG): `ip.dst == 192.168.100.20 && (icmp || udp || (tcp.flags.syn == 1 && tcp.flags.fin == 1) || tcp.flags == 0x000 || tcp.flags.urg == 1)`

### 1.4 Ejercicio 4 – Guardar salida de Nmap (-oN)

`sudo nmap -n -sS -oN escaneo_tcpsyn.txt $MIP`

📸 **Captura de pantalla:** contenido del fichero (`cat escaneo_tcpsyn.txt`), ubicado en `nmap_meta/escaneo_tcpsyn.txt`.

**Relación de puertos:**

- **Abiertos (23):** 21 ftp, 22 ssh, 23 telnet, 25 smtp, 53 domain, 80 http, 111 rpcbind, 139 netbios-ssn, 445 microsoft-ds, 512 exec, 513 login, 514 shell, 1099 rmiregistry, 1524 ingreslock, 2049 nfs, 2121 ccproxy-ftp, 3306 mysql, 5432 postgresql, 5900 vnc, 6000 X11, 6667 irc, 8009 ajp13, 8180 unknown.
- **Cerrados (977):** el resto de los 1000 puertos más comunes. Nmap no los lista uno a uno, solo indica `Not shown: 977 closed tcp ports (reset)`: respondieron con RST.
- **Filtrados (0):** no hay ninguno. Metasploitable2 no tiene cortafuegos, así que todos los puertos responden (SYN-ACK o RST) y ninguno se queda sin respuesta.

## 2. FASE INTERMEDIA – Scripts NSE y Escaneos Ampliados

### 2.1 Ejercicio 5 – Escaneo con scripts por defecto

`sudo nmap -n -sC $MIP`

> El enunciado pide detección de versiones + scripts por defecto, es decir `sudo nmap -n -sV -sC $MIP` (equivalente a `--script=default`). En `05_sC.txt` consta que se ejecutó solo `-sC`.

📸 **Captura de pantalla:** salida de Nmap en la terminal (`nmap_meta/05_sC.txt`).

**Scripts NSE ejecutados** (aparecen en la salida con `|` o `|_`):

| Puerto / ámbito | Script | Información obtenida |
|---|---|---|
| 21 ftp | `ftp-syst`, `ftp-anon` | vsFTPd 2.3.4, login anónimo permitido (código 230) |
| 22 ssh | `ssh-hostkey` | Claves DSA 1024 y RSA 2048 |
| 25 smtp | `smtp-commands`, `ssl-cert`, `ssl-date`, `sslv2` | Comandos SMTP (incluye VRFY), certificado caducado en 2010, SSLv2 con cifrados débiles |
| 53 domain | `dns-nsid` | `bind.version: 9.4.2` |
| 80 http | `http-title` | "Metasploitable2 - Linux" |
| 111 rpcbind | `rpcinfo` | Programas RPC: nfs, mountd, nlockmgr, status |
| 3306 mysql | `mysql-info` | MySQL 5.0.51a-3ubuntu5, salt, capacidades |
| 5432 postgresql | `ssl-cert`, `ssl-date` | Certificado de ubuntu804-base.localdomain |
| 5900 vnc | `vnc-info` | Protocolo 3.3, autenticación VNC |
| 8009 ajp13 | `ajp-methods` | Sin respuesta válida a OPTIONS |
| 8180 http | `http-title`, `http-favicon` | Apache Tomcat/5.5 |
| Host | `smb-os-discovery`, `smb-security-mode`, `smb2-time`, `clock-skew`, `nbstat` | Samba 3.0.20-Debian, nombre METASPLOITABLE, *message signing* deshabilitado, cuenta guest |

**Tráfico extra generado por los scripts:** la captura contiene muchos más protocolos de aplicación que un escaneo de puertos: HTTP (106 tramas), FTP (88), SMB/NBSS (66), SSH (38), TLS (67), SMTP (49), MySQL (23), VNC (22), PostgreSQL, RPC/portmap, RMI, IRC, X11, Telnet… Todas las peticiones HTTP llevan el User-Agent `Mozilla/5.0 (compatible; Nmap Scripting Engine; https://nmap.org/book/nse.html)`, lo que delata a Nmap muy fácilmente.

**Follow TCP Stream (petición HTTP):** en el stream `tcp.stream eq 1124` se ve la petición `GET / HTTP/1.1` con el User-Agent de NSE y la respuesta `HTTP/1.1 200 OK (text/html)` con la cabecera `Server: Apache/2.2.8 (Ubuntu) DAV/2` y el HTML de la página, de donde `http-title` saca el título "Metasploitable2 - Linux". En otros streams se ven peticiones de otros scripts: `OPTIONS /`, `PROPFIND /`, `GET /robots.txt`, `GET /.git/HEAD`, `GET /HNAP1`, `GET /favicon.ico`…

📸 **Capturas Wireshark** (`Wire_meta/05_scripts_nmap.pcapng`):
- Peticiones HTTP de NSE: `http.request && http.user_agent contains "Nmap"`
- Tráfico SMB generado por los scripts smb-*: `smb || smb2 || nbss`
- Otros protocolos de scripts: `ftp || ssh || smtp || mysql || vnc || dns`
- Follow TCP Stream: filtrar `tcp.stream eq 1124` → clic derecho sobre el `GET /` → *Follow → TCP Stream* (Ctrl+Alt+Shift+T)

### 2.2 Ejercicio 6 – Escaneo TCP de todos los puertos

`sudo nmap -n -p- -sS -sV $MIP`

📸 **Captura de pantalla:** salida de Nmap en la terminal (`nmap_meta/06_all_ports_sV.txt`).

Al escanear los 65535 puertos aparecen **30 abiertos**, 7 más que en el top 1000: `3632 distccd`, `6697 irc (UnrealIRCd)`, `8787 drb (Ruby DRb RMI)`, `41072 nlockmgr`, `42198 status`, `42518 mountd` y `53540 java-rmi`. Las versiones de todos los servicios aparecen en la tabla del ejercicio 3.

En Wireshark (131 936 tramas en total):
- **65 631 SYN** consecutivos enviados desde Kali (un SYN por puerto más algunas retransmisiones), con el puerto de destino aumentando sin parar.
- **65 513 RST, ACK** (puertos cerrados).
- **125 SYN, ACK** (puertos abiertos, más los handshakes completos de `-sV`).

**¿Cuánto tiempo tarda?** 139.49 s (unos 2 min 20 s), frente a los 0.34 s del escaneo de los 1000 puertos más comunes. Gran parte del tiempo extra se debe a `-sV`, que se conecta a cada servicio abierto y espera banners/respuestas.

**¿Por qué es un escaneo fácil de detectar?** Porque una sola IP de origen envía decenas de miles de SYN a puertos distintos del mismo destino en muy poco tiempo, y la mayoría reciben RST. Es un patrón muy anómalo que cualquier IDS/IPS (Snort, Suricata) o cortafuegos detecta con reglas de *port scan* por umbral. Además `-sV` completa conexiones, deja huella en los logs de los servicios y envía sondas con firmas reconocibles.

📸 **Capturas Wireshark** (`Wire_meta/06_tcp_all_ports.pcapng`):
- SYN consecutivos: `tcp.flags == 0x002`   (o `tcp.flags.syn == 1 && tcp.flags.ack == 0`)
- Respuestas SYN, ACK (puertos abiertos): `tcp.flags == 0x012`
- Respuestas RST, ACK (puertos cerrados): `tcp.flags == 0x014`
- (Opcional) *Statistics → I/O Graphs* o *Statistics → Conversations → TCP* para ver el volumen de paquetes.

### 2.3 Ejercicio 7 – Escaneo UDP top 20

`sudo nmap -n -sU --top-ports 20 $MIP`

📸 **Captura de pantalla:** salida de Nmap en la terminal (`nmap_meta/07_sU20.txt`).

**Resultado:**
- `open`: 53/udp (domain), 137/udp (netbios-ns)
- `closed`: 67, 135, 139, 1900, 49152
- `open|filtered`: los 13 restantes (68, 69, 123, 138, 161, 162, 445, 500, 514, 520, 631, 1434, 4500)

**En Wireshark** se ven datagramas UDP de Kali a 192.168.100.20. Muchos llevan carga específica del protocolo: `DNS TXT version.bind`, `NBNS NBSTAT`, `SNMP get-request`, `NTP`, `TFTP Read Request`, `IKE`, `SSDP M-SEARCH`, `DHCP Inform`, `RIPv1 Request`, `Portmap`…
- Los puertos **cerrados** responden con `ICMP Destination unreachable (Port unreachable)` (tipo 3, código 3).
- Los **abiertos** responden con datos UDP del servicio (`DNS ... response`, `NBNS Name query response NBSTAT`).
- Los **open|filtered** no responden, y Nmap repite la sonda (p. ej. a los 1.2 s vuelve a mandar a 514, 631, 162, 68, 4500…).

**UDP frente a TCP:**
- TCP tiene un handshake que siempre da respuesta (SYN-ACK si está abierto, RST si está cerrado), así que el estado se sabe con seguridad y rápido.
- UDP no tiene conexión: un puerto abierto puede no contestar nada si la sonda no es válida para el servicio. Por eso Nmap no distingue entre "abierto que no contesta" y "filtrado por un firewall" y lo marca `open|filtered`. Solo hay certeza cuando llega una respuesta UDP (`open`) o un ICMP Port Unreachable (`closed`).
- Linux limita la cantidad de mensajes ICMP de error que envía por segundo, así que en escaneos UDP grandes hace falta repetir sondas y esperar timeouts. Por eso el escaneo UDP es mucho más lento y menos fiable que el TCP (aquí fue rápido, 1.37 s, porque solo eran 20 puertos).

📸 **Capturas Wireshark** (`Wire_meta/07_udp_top20.pcapng`):
- Datagramas UDP de Kali a la víctima: `udp && ip.src == 192.168.100.10 && ip.dst == 192.168.100.20`
- ICMP Port Unreachable: `icmp.type == 3 && icmp.code == 3 && ip.src == 192.168.100.20`
- Respuestas UDP reales (puertos abiertos): `udp && ip.src == 192.168.100.20`

## 3.FASE AVANZADA

### 3.1 Ejercicio 8 – Enumeración HTTP

`sudo nmap -n -p 80,443,8080 --script http-enum,http-title,http-headers $MIP`

📸 **Captura de pantalla:** salida de Nmap en la terminal (`nmap_meta/08_httpEnum.txt`).

**Resultados:**
- 80/tcp abierto; 443 y 8080 cerrados (el Tomcat está en el **8180**, que no entra en este escaneo).
- `http-headers`: `Server: Apache/2.2.8 (Ubuntu) DAV/2` y `X-Powered-By: PHP/5.2.4-2ubuntu5.10` (versiones muy antiguas).
- `http-title`: "Metasploitable2 - Linux".
- `http-enum` encuentra estas rutas: `/tikiwiki/`, `/test/`, `/phpinfo.php`, `/phpMyAdmin/`, `/doc/`, `/icons/`, `/index/`.

Para encontrarlas, `http-enum` prueba cientos de rutas conocidas. En la captura hay más de 700 respuestas `404 Not Found` y solo unas pocas `200 OK`.

**Rutas comprobadas desde el navegador de Kali** (📸 una captura de pantalla de cada una):

| URL | Por qué interesa |
|---|---|
| `http://192.168.100.20/phpinfo.php` | Muestra la configuración completa de PHP: versión, rutas del servidor, módulos, variables. Mucha información para preparar un ataque. |
| `http://192.168.100.20/phpMyAdmin/` | Panel de administración de MySQL expuesto. Se puede probar con credenciales débiles o por defecto (p. ej. `root` sin contraseña). |
| `http://192.168.100.20/tikiwiki/` | CMS TikiWiki antiguo con vulnerabilidades conocidas (p. ej. RCE en `tiki-graph_formula.php`). |
| `http://192.168.100.20/test/` y `/doc/` | Listado de directorios habilitado (*directory listing*): se pueden ver ficheros del servidor. |

📸 **Captura Wireshark** (`Wire_meta/08_httpEnum.pcapng`, opcional):
- Rutas que existen: `http.response.code == 200 || http.response.code == 301 || http.response.code == 403`
- Volumen de rutas probadas (fuerza bruta de http-enum): `http.response.code == 404`

### 3.2. Ejercicio 9 – Enumeración FTP

`sudo nmap -n -p 21 --script ftp-anon,ftp-bounce,ftp-syst $MIP`

📸 **Captura de pantalla:** salida de Nmap en la terminal (`nmap_meta/09_ftpEnum.txt`).

**Resultados:**
- `ftp-anon`: **Anonymous FTP login allowed (FTP code 230)**.
- `ftp-syst`: servidor `vsFTPd 2.3.4`, sesión iniciada como `ftp`, canal de control y de datos **en texto plano**.
- `ftp-bounce`: no aparece en la salida, así que el servidor **no** es vulnerable a FTP bounce.

**Análisis en Wireshark** (`Wire_meta/09_ftp_enum.pcapng`). Cada script abre su propia conexión al puerto 21:
1. Banner del servidor: `220 (vsFTPd 2.3.4)`.
2. Login anónimo: `USER anonymous` → `331 Please specify the password.` → `PASS IEUser@` → **`230 Login successful.`** Las credenciales viajan sin cifrar y se pueden leer en la captura.
3. `ftp-syst`: `SYST` → `215 UNIX Type: L8` y `STAT` → `211-FTP server status: ... Connected to 192.168.100.10 ...`
4. `ftp-anon`: `PASV` → `227 Entering Passive Mode (192,168,100,20,97,191)` y `LIST` → `150 Here comes the directory listing.`
5. `ftp-bounce`: `PORT 10,0,0,1,80,80` (intenta que el servidor se conecte a una IP de terceros) → **`500 Illegal PORT command.`** El servidor lo rechaza, por lo que no es vulnerable a bounce.
6. Cierre: `QUIT` → `221 Goodbye.`

📸 **Capturas Wireshark** (`Wire_meta/09_ftp_enum.pcapng`):
- Todos los comandos y respuestas FTP: `ftp`
- Solo los comandos (USER, PASS, SYST, PASV, PORT, LIST, STAT, QUIT): `ftp.request`
- Credenciales en claro: `ftp.request.command == "USER" || ftp.request.command == "PASS"`
- Login anónimo correcto: `ftp.response.code == 230`
- Intento de bounce rechazado: `ftp.request.command == "PORT" || ftp.response.code == 500`
- Flujo TCP: seleccionar el paquete `230 Login successful.` → clic derecho → *Follow → TCP Stream* (o filtrar `tcp.stream eq N` con el N de ese paquete)

### 3.3 Ejercicio 12 – Enumeración SMB

``` bash
sudo nmap -n -p 139,445 --script smb-enum-shares,smb-enum-users $MIP
smbmap -H $MIP
smbmap -H $MIP -u USUARIO -p CLAVE
```

📸 **Captura de pantalla:** salida de Nmap en la terminal (`nmap_meta/10_smbEnum.txt`).

**Shares encontrados (`smb-enum-shares`, sesión anónima `<blank>`):**

| Share | Tipo | Ruta | Acceso anónimo | Comentario |
|---|---|---|---|---|
| `ADMIN$` | IPC | C:\tmp | none | IPC Service (Samba 3.0.20-Debian) |
| `IPC$` | IPC | C:\tmp | **READ/WRITE** | IPC Service (Samba 3.0.20-Debian) |
| `opt` | Disco | C:\tmp | none | — |
| `print$` | Disco | C:\var\lib\samba\printers | none | Printer Drivers |
| `tmp` | Disco | C:\tmp | **READ/WRITE** | "oh noes!" |

Lo más grave es el share **`tmp`**: cualquiera puede leer y escribir en él sin credenciales. Se podrían subir ficheros al servidor y, junto con la versión vulnerable Samba 3.0.20, es un vector claro de ataque. Además `IPC$` admite sesiones nulas, que permiten enumerar el servidor por RPC.

**Usuarios (`smb-enum-users`):** el script no muestra resultados. En la captura se ve que llega a hacer `SAMR Connect4 → EnumDomains → LookupDomain METASPLOITABLE → OpenDomain → QueryDisplayInfo`, pero la respuesta a `QueryDisplayInfo` aparece como *Malformed Packet* y el script no puede listar las cuentas. Como alternativa se pueden enumerar los usuarios con `enum4linux -U $MIP` o con `rpcclient -U "" -N $MIP -c enumdomusers`.

**Enumeración con smbmap:**

- Sin credenciales: `smbmap -H 192.168.100.20`
  📸 Captura de pantalla de la salida. *(Lo esperable: `tmp` con READ, WRITE y `IPC$` accesible, igual que con Nmap.)*
- Con credenciales: Metasploitable2 muestra en su propio banner de login las credenciales por defecto **`msfadmin` / `msfadmin`**, que también son válidas para SMB:
  `smbmap -H 192.168.100.20 -u msfadmin -p msfadmin`
  📸 Captura de pantalla de la salida. *(Lo esperable: además de los anteriores, acceso al share personal `msfadmin`/home del usuario y permisos ampliados.)*
  Para listar el contenido de un share de forma recursiva: `smbmap -H 192.168.100.20 -u msfadmin -p msfadmin -r tmp`

> ✏️ Pendiente: ejecutar los dos comandos `smbmap`, pegar sus capturas y ajustar la descripción a la salida real.

📸 **Capturas Wireshark** (`Wire_meta/10_smbEnum.pcapng`, opcional):
- Conexión a los shares (incluido el `nmap-share-test` falso, que devuelve `STATUS_BAD_NETWORK_NAME`): `smb.cmd == 0x75`
- Enumeración de shares por RPC (`NetShareEnumAll`): `srvsvc`
- Intento de enumeración de usuarios: `samr || lsarpc`
