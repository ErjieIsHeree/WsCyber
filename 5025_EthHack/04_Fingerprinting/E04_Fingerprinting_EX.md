# Fingerprinting con NMAP

> **Entorno:** Kali Linux (`KALI_IP = 192.168.100.10`) y Metasploitable2 (`META_IP = 192.168.100.20`) en una red interna de VirtualBox aislada (192.168.100.0/24).
> Variables usadas en los comandos: `N=192.168.100.0/24` y `MIP=192.168.100.20`.
> Las salidas de Nmap están en `metasploitable2/nmap_meta/` y las capturas de Wireshark en `metasploitable2/Wire_meta/`.

## 1. FASE BÁSICA – Descubrimiento y Reconocimiento

### 1.1 Ejercicio 1 – Ping Scan (host up/down)

`sudo nmap -n -sn --disable-arp-ping $N`

> La opción -n sirve para desactivar rDNS que usa nmap por defecto, al no existir servidor DNS nmap falla, por lo que es necesario desactivarlo.

![Salida de nmap -sn: 256 IPs escaneadas, 2 hosts activos](img/01_NmapSn.png)

**¿Qué indica Nmap en su salida?**

Tras el escaneo de la network 192.168.100.0/24 nmap muestra que hay dos hosts activos. El propio de kali (192.168.100.10) y el de metasploitable2 (192.168.100.20): `256 IP addresses (2 hosts up) scanned in 26.65 seconds`.

**¿Qué tramas ves para un host que está "up"?**

En la captura hay 3694 tramas, de las cuales 3668 son ARP y solo 22 ICMP y 4 TCP. Aunque se use `--disable-arp-ping`, para poder mandar cualquier paquete IP dentro de la LAN el kernel necesita la MAC de destino, así que se lanza un `ARP Who has 192.168.100.X?` para cada IP del rango; solo 192.168.100.20 contesta (`192.168.100.20 is at 08:00:27:9f:55:f5`).
Las sondas completas de host discovery de Nmap con privilegios son: ICMP Echo Request, TCP SYN al 443, TCP ACK al 80 e ICMP Timestamp Request (se ven, por ejemplo, contra la dirección de broadcast 192.168.100.255). Para el host .20 basta la primera (Echo Request → Echo Reply), por lo que Nmap ya no envía el resto.

- Tramas ARP: `arp`
  ![Wireshark: barrido ARP Who has a todas las IPs del rango](img/01_WsArp.png)
- ARP del host vivo (pregunta + respuesta): `arp.dst.proto_ipv4 == 192.168.100.20 || arp.src.proto_ipv4 == 192.168.100.20`
  ![Wireshark: petición y respuesta ARP del host vivo 192.168.100.20](img/01_WsUpHostArp.png)
- Echo Request / Echo Reply del host vivo: `icmp && ip.addr == 192.168.100.20`
  (solo peticiones: `icmp.type == 8`; solo respuestas: `icmp.type == 0`)
  ![Wireshark: Echo Request y Echo Reply con el host vivo 192.168.100.20](img/01_WsUpHostIcmp.png)
- Resto de sondas de descubrimiento (TCP 443/80, Timestamp): `ip.src == 192.168.100.10 && (tcp || icmp.type == 13)`
  ![Wireshark: sondas ICMP Echo, TCP SYN 443, TCP ACK 80 y Timestamp a la dirección de broadcast](img/01_Ws255Discover.png)

### 1.2  Ejercicio 2 – Escaneo TCP HALF CONNECT

`sudo nmap -n -sS $MIP`

![Salida de nmap -sS: 23 puertos TCP abiertos y 977 cerrados](img/02_NmapSs.png)

El escaneo SYN (half-open) envía solo un SYN a cada puerto y nunca completa el three-way handshake. Resultado: **23 puertos abiertos** y **977 cerrados** (`Not shown: 977 closed tcp ports (reset)`), escaneo hecho en 0.34 s.

![Wireshark: SYN scan, SYN de Kali y respuestas SYN-ACK (abierto) o RST-ACK (cerrado)](img/02_WsSynScan.png)

Puertos seleccionados (comprobados en `Wire_meta/02_tcp_basico.pcapng`):

| Puerto          | Estado  | Secuencia observada                                               |
| --------------- | ------- | ----------------------------------------------------------------- |
| 21/tcp (ftp)    | Abierto | `39691 → 21 [SYN]` → `21 → 39691 [SYN, ACK]` → `39691 → 21 [RST]` |
| 22/tcp (ssh)    | Abierto | `39691 → 22 [SYN]` → `22 → 39691 [SYN, ACK]` → `39691 → 22 [RST]` |
| 443/tcp (https) | Cerrado | `39691 → 443 [SYN]` → `443 → 39691 [RST, ACK]`                    |
| 3389/tcp (rdp)  | Cerrado | `39691 → 3389 [SYN]` → `3389 → 39691 [RST, ACK]`                  |

- **Puerto abierto:** SYN → SYN-ACK → RST. Kali manda el RST en lugar del ACK final, así la conexión nunca llega a establecerse y el servicio no suele registrarla en sus logs.
- **Puerto cerrado:** SYN → RST-ACK. El propio sistema operativo de la víctima rechaza la conexión.

- Puerto abierto 21: `ip.addr == 192.168.100.20 && tcp.port == 21`
  ![Wireshark: puerto 21 abierto, SYN → SYN-ACK → RST](img/02_WsOpen21.png)
- Puerto abierto 22: `ip.addr == 192.168.100.20 && tcp.port == 22`
  ![Wireshark: puerto 22 abierto, SYN → SYN-ACK → RST](img/02_WsOpen22.png)
- Puerto cerrado 443: `ip.addr == 192.168.100.20 && tcp.port == 443`
  ![Wireshark: puerto 443 cerrado, SYN → RST-ACK](img/02_WsClosed443.png)
- Puerto cerrado 3389: `ip.addr == 192.168.100.20 && tcp.port == 3389`
  ![Wireshark: puerto 3389 cerrado, SYN → RST-ACK](img/02_WsClosed3389.png)

### 1.3 Ejercicio 3 – Detección de servicios y sistema operativo

`sudo nmap -n -sV -O $MIP`

![Salida de nmap -sV -O: versiones de servicios y estimación de SO Linux 2.6](img/03_NmapSvO.png)

**Sistema operativo:** Nmap no da una coincidencia exacta (`No exact OS matches for host`), pero la huella TCP/IP (TTL = 64 → `T=40` en hexadecimal, ventana `16A0`, opciones TCP `M5B4ST11NW7`) corresponde a un **kernel Linux 2.6.x**, a 1 salto de red. La detección de servicios lo confirma: `OSs: Unix, Linux; CPE: cpe:/o:linux:linux_kernel`, y el SMB indica `Unix (Samba 3.0.20-Debian)` sobre Ubuntu 8.04.

**Servicios de interés para la fase de explotación:**

| Puerto      | Servicio / versión           | Motivo                                                                                                                                       |
| ----------- | ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| 21/tcp      | **vsftpd 2.3.4**             | Versión con backdoor (CVE-2011-2523): un usuario que termine en `:)` abre una shell de root en el puerto 6200. Además permite login anónimo. |
| 139,445/tcp | **Samba smbd 3.0.20-Debian** | Vulnerable a *usermap_script* (CVE-2007-2447): ejecución remota de comandos sin autenticación.                                               |
| 6667/tcp    | **UnrealIRCd** (3.2.8.1)     | Versión con backdoor (CVE-2010-2075): ejecución remota de comandos.                                                                          |

Otros servicios destacables: `1524/tcp bindshell (Metasploitable root shell)` que da una shell de root directa, `3632/tcp distccd v1` (CVE-2004-2687), `2121/tcp ProFTPD 1.3.1`, `3306 MySQL 5.0.51a` y `5432 PostgreSQL 8.3`.

![Salida de nmap -sV -O filtrada: vsftpd 2.3.4, Samba en 139/445 y UnrealIRCd en 6667](img/03_NmapSvOGrep.png)

### 1.4 Ejercicio 4 – Guardar salida de Nmap (-oN)

`sudo nmap -n -sS -oN escaneo_tcpsyn.txt $MIP`

![Contenido del fichero escaneo_tcpsyn.txt generado con nmap -oN](img/04_NmapOn.png)

**Relación de puertos:**

- **Abiertos (23):** 21 ftp, 22 ssh, 23 telnet, 25 smtp, 53 domain, 80 http, 111 rpcbind, 139 netbios-ssn, 445 microsoft-ds, 512 exec, 513 login, 514 shell, 1099 rmiregistry, 1524 ingreslock, 2049 nfs, 2121 ccproxy-ftp, 3306 mysql, 5432 postgresql, 5900 vnc, 6000 X11, 6667 irc, 8009 ajp13, 8180 unknown.
- **Cerrados (977):** el resto de los 1000 puertos más comunes. Nmap no los lista uno a uno, solo indica `Not shown: 977 closed tcp ports (reset)`: respondieron con RST.
- **Filtrados (0):** no hay ninguno. Metasploitable2 no tiene cortafuegos, así que todos los puertos responden (SYN-ACK o RST) y ninguno se queda sin respuesta.

## 2. FASE INTERMEDIA – Scripts NSE y Escaneos Ampliados

### 2.1 Ejercicio 5 – Escaneo con scripts por defecto

`sudo nmap -n -sV -sC $MIP`

![Salida de nmap -sV -sC (1/3): scripts ftp-anon, ftp-syst, ssh-hostkey, smtp y dns-nsid](img/05_NmapSvSc1.png)
![Salida de nmap -sV -sC (2/3): http-title, rpcinfo, mysql-info, ssl-cert y vnc-info](img/05_NmapSvSc2.png)
![Salida de nmap -sV -sC (3/3): Tomcat en 8180 y scripts de host smb-os-discovery y smb-security-mode](img/05_NmapSvSc3.png)

**Scripts NSE ejecutados** (aparecen en la salida con `|` o `|_`):

| Puerto / ámbito | Script                                                                       | Información obtenida                                                                      |
| --------------- | ---------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| 21 ftp          | `ftp-syst`, `ftp-anon`                                                       | vsFTPd 2.3.4, login anónimo permitido (código 230)                                        |
| 22 ssh          | `ssh-hostkey`                                                                | Claves DSA 1024 y RSA 2048                                                                |
| 25 smtp         | `smtp-commands`, `ssl-cert`, `ssl-date`, `sslv2`                             | Comandos SMTP (incluye VRFY), certificado caducado en 2010, SSLv2 con cifrados débiles    |
| 53 domain       | `dns-nsid`                                                                   | `bind.version: 9.4.2`                                                                     |
| 80 http         | `http-title`                                                                 | "Metasploitable2 - Linux"                                                                 |
| 111 rpcbind     | `rpcinfo`                                                                    | Programas RPC: nfs, mountd, nlockmgr, status                                              |
| 3306 mysql      | `mysql-info`                                                                 | MySQL 5.0.51a-3ubuntu5, salt, capacidades                                                 |
| 5432 postgresql | `ssl-cert`, `ssl-date`                                                       | Certificado de ubuntu804-base.localdomain                                                 |
| 5900 vnc        | `vnc-info`                                                                   | Protocolo 3.3, autenticación VNC                                                          |
| 8009 ajp13      | `ajp-methods`                                                                | Sin respuesta válida a OPTIONS                                                            |
| 8180 http       | `http-title`, `http-favicon`                                                 | Apache Tomcat/5.5                                                                         |
| Host            | `smb-os-discovery`, `smb-security-mode`, `smb2-time`, `clock-skew`, `nbstat` | Samba 3.0.20-Debian, nombre METASPLOITABLE, *message signing* deshabilitado, cuenta guest |

**Tráfico extra generado por los scripts:** la captura contiene muchos más protocolos de aplicación que un escaneo de puertos: HTTP (106 tramas), FTP (88), SMB/NBSS (66), SSH (38), TLS (67), SMTP (49), MySQL (23), VNC (22), PostgreSQL, RPC/portmap, RMI, IRC, X11, Telnet… Todas las peticiones HTTP llevan el User-Agent `Mozilla/5.0 (compatible; Nmap Scripting Engine; https://nmap.org/book/nse.html)`, lo que delata a Nmap muy fácilmente.

**Follow TCP Stream (petición HTTP):** en el stream `tcp.stream eq 1124` se ve la petición `GET / HTTP/1.1` con el User-Agent de NSE y la respuesta `HTTP/1.1 200 OK (text/html)` con la cabecera `Server: Apache/2.2.8 (Ubuntu) DAV/2` y el HTML de la página, de donde `http-title` saca el título "Metasploitable2 - Linux". En otros streams se ven peticiones de otros scripts: `OPTIONS /`, `PROPFIND /`, `GET /robots.txt`, `GET /.git/HEAD`, `GET /HNAP1`, `GET /favicon.ico`…

- Peticiones HTTP de NSE: `http.request && http.user_agent contains "Nmap"`
  ![Wireshark: peticiones HTTP de NSE con User-Agent de Nmap](img/05_WsHttpNse.png)
  *Ver más en metasploitable2/Wire_meta/05_scripts_nmap.pcapng*
- Tráfico SMB generado por los scripts smb-*: `smb || smb2 || nbss`
  ![Wireshark: tráfico SMB de los scripts smb-* (Negotiate, Session Setup anónimo, Tree Connect a IPC$)](img/05_WsSmb.png)
  *Ver más en metasploitable2/Wire_meta/05_scripts_nmap.pcapng*
- Otros protocolos de scripts: `ftp || ssh || smtp || mysql || vnc || dns`
  ![Wireshark: tráfico DNS, SSH, VNC y MySQL generado por los scripts NSE](img/05_WsScriptProtos.png)
  *Ver más en metasploitable2/Wire_meta/05_scripts_nmap.pcapng*
- Follow TCP Stream: filtrar `tcp.stream eq 1124` → clic derecho sobre el `GET /` → *Follow → TCP Stream* (Ctrl+Alt+Shift+T)
  ![Wireshark Follow TCP Stream: GET / y respuesta de Apache con la página de Metasploitable2](img/05_WsFollowHttp.png)

### 2.2 Ejercicio 6 – Escaneo TCP de todos los puertos

`sudo nmap -n -p- -sS -sV $MIP`

![Salida de nmap -p- -sS -sV: 30 puertos abiertos en 139.49 s](img/06_NmapAllPortsSv.png)

Al escanear los 65535 puertos aparecen **30 abiertos**, 7 más que en el top 1000: `3632 distccd`, `6697 irc (UnrealIRCd)`, `8787 drb (Ruby DRb RMI)`, `41072 nlockmgr`, `42198 status`, `42518 mountd` y `53540 java-rmi`. Las versiones de todos los servicios aparecen en la tabla del ejercicio 3.

En Wireshark (131 936 tramas en total):

- **65 631 SYN** consecutivos enviados desde Kali (un SYN por puerto más algunas retransmisiones), con el puerto de destino aumentando sin parar.
- **65 513 RST, ACK** (puertos cerrados).
- **125 SYN, ACK** (puertos abiertos, más los handshakes completos de `-sV`).

**¿Cuánto tiempo tarda?** 139.49 s (unos 2 min 20 s), frente a los 0.34 s del escaneo de los 1000 puertos más comunes. Gran parte del tiempo extra se debe a `-sV`, que se conecta a cada servicio abierto y espera banners/respuestas.

**¿Por qué es un escaneo fácil de detectar?** Porque una sola IP de origen envía decenas de miles de SYN a puertos distintos del mismo destino en muy poco tiempo, y la mayoría reciben RST. Es un patrón muy anómalo que cualquier IDS/IPS (Snort, Suricata) o cortafuegos detecta con reglas de *port scan* por umbral. Además `-sV` completa conexiones, deja huella en los logs de los servicios y envía sondas con firmas reconocibles.

- SYN consecutivos: `tcp.flags == 0x002`   (o `tcp.flags.syn == 1 && tcp.flags.ack == 0`)
  ![Wireshark: SYN consecutivos de Kali a puertos distintos](img/06_WsSyn.png)
- Respuestas SYN, ACK (puertos abiertos): `tcp.flags == 0x012`
  ![Wireshark: respuestas SYN-ACK de los puertos abiertos](img/06_WsSynAck.png)
- Respuestas RST, ACK (puertos cerrados): `tcp.flags == 0x014`
  ![Wireshark: respuestas RST-ACK de los puertos cerrados](img/06_WsRstAck.png)

### 2.3 Ejercicio 7 – Escaneo UDP top 20

`sudo nmap -n -sU --top-ports 20 $MIP`

![Salida de nmap -sU --top-ports 20: estados open, closed y open|filtered](img/07_NmapSu20.png)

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

- Datagramas UDP de Kali a la víctima: `udp && ip.src == 192.168.100.10 && ip.dst == 192.168.100.20`
  ![Wireshark: sondas UDP de Kali con carga específica de cada protocolo](img/07_WsUdpProbes.png)
  *Ver más en metasploitable/Wire_meta/07_udp_top20.pcapng*
- ICMP Port Unreachable: `icmp.type == 3 && icmp.code == 3 && ip.src == 192.168.100.20`
  ![Wireshark: ICMP Port Unreachable de los puertos UDP cerrados](img/07_WsIcmpUnreach.png)
- Respuestas UDP reales (puertos abiertos): `udp && ip.src == 192.168.100.20`
  ![Wireshark: respuestas UDP de la víctima (NBNS y DNS) junto a los ICMP Port Unreachable](img/07_WsUdpReplies.png)

## 3.FASE AVANZADA

### 3.1 Ejercicio 8 – Enumeración HTTP

`sudo nmap -n -p 80,443,8080 --script http-enum,http-title,http-headers $MIP`

![Salida de nmap con http-enum, http-title y http-headers en el puerto 80](img/08_NmapHttpEnum.png)

**Resultados:**

- 80/tcp abierto; 443 y 8080 cerrados (el Tomcat está en el **8180**, que no entra en este escaneo).
- `http-headers`: `Server: Apache/2.2.8 (Ubuntu) DAV/2` y `X-Powered-By: PHP/5.2.4-2ubuntu5.10` (versiones muy antiguas).
- `http-title`: "Metasploitable2 - Linux".
- `http-enum` encuentra estas rutas: `/tikiwiki/`, `/test/`, `/phpinfo.php`, `/phpMyAdmin/`, `/doc/`, `/icons/`, `/index/`.

Para encontrarlas, `http-enum` prueba cientos de rutas conocidas. En la captura hay más de 700 respuestas `404 Not Found` y solo unas pocas `200 OK`.

**Rutas comprobadas desde el navegador de Kali** (TODO 📸 una captura de pantalla de cada una):

| URL                                     | Por qué interesa                                                                                                                      |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `http://192.168.100.20/phpinfo.php`     | Muestra la configuración completa de PHP: versión, rutas del servidor, módulos, variables. Mucha información para preparar un ataque. |
| `http://192.168.100.20/phpMyAdmin/`     | Panel de administración de MySQL expuesto. Se puede probar con credenciales débiles o por defecto (p. ej. `root` sin contraseña).     |
| `http://192.168.100.20/tikiwiki/`       | CMS TikiWiki antiguo con vulnerabilidades conocidas (p. ej. RCE en `tiki-graph_formula.php`).                                         |
| `http://192.168.100.20/test/` y `/doc/` | Listado de directorios habilitado (*directory listing*): se pueden ver ficheros del servidor.                                         |

- Rutas que existen: `http.response.code == 200 || http.response.code == 301 || http.response.code == 403`
  ![Wireshark: respuestas HTTP 200 y 403 de las rutas que existen](img/08_WsHttpFound.png)
- Volumen de rutas probadas (fuerza bruta de http-enum): `http.response.code == 404`
  ![Wireshark: cientos de respuestas 404 Not Found de la fuerza bruta de http-enum](img/08_WsHttp404.png)
  *Ver más en metasploitable/Wire_meta/08_httpEnum.pcapng*

### 3.2. Ejercicio 9 – Enumeración FTP

`sudo nmap -n -p 21 --script ftp-anon,ftp-bounce,ftp-syst $MIP`

![Salida de nmap con ftp-anon, ftp-bounce y ftp-syst en el puerto 21](img/09_NmapFtpEnum.png)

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

- Todos los comandos y respuestas FTP: `ftp`
  ![Wireshark: todos los comandos y respuestas FTP de los scripts](img/09_WsFtp.png)
- Solo los comandos (USER, PASS, SYST, PASV, PORT, LIST, STAT, QUIT): `ftp.request`
  ![Wireshark: comandos FTP enviados por Kali](img/09_WsFtpRequests.png)
- Credenciales en claro: `ftp.request.command == "USER" || ftp.request.command == "PASS"`
  ![Wireshark: credenciales FTP en claro, USER anonymous y PASS IEUser@](img/09_WsFtpCreds.png)
- Login anónimo correcto: `ftp.response.code == 230`
  ![Wireshark: respuestas 230 Login successful del login anónimo](img/09_WsFtp230.png)
- Intento de bounce rechazado: `ftp.request.command == "PORT" || ftp.response.code == 500`
  ![Wireshark: intento de FTP bounce con PORT rechazado con 500 Illegal PORT command](img/09_WsFtpBounce.png)
- Flujo TCP: seleccionar el paquete `230 Login successful.` → clic derecho → *Follow → TCP Stream* (o filtrar `tcp.stream eq N` con el N de ese paquete)
  ![Wireshark Follow TCP Stream: sesión FTP anónima completa de USER a QUIT](img/09_WsFollowFtp.png)

### 3.3 Ejercicio 10 – Enumeración SMB

``` bash
sudo nmap -n -p 139,445 --script smb-enum-shares,smb-enum-users $MIP
nxc smb 192.168.100.20 -u '' -p '' --shares
nxc smb 192.168.100.20 -u <USUARIO> -p <CONTRASEÑA> --shares
```

![Salida de nmap smb-enum-shares (1/2): shares ADMIN$, IPC$, opt y print$](img/10_NmapSmbEnum1.png)
![Salida de nmap smb-enum-shares (2/2): share tmp con acceso anónimo READ/WRITE](img/10_NmapSmbEnum2.png)

**Shares encontrados (`smb-enum-shares`, sesión anónima `<blank>`):**

| Share    | Tipo  | Ruta                      | Acceso anónimo | Comentario                        |
| -------- | ----- | ------------------------- | -------------- | --------------------------------- |
| `ADMIN$` | IPC   | C:\tmp                    | none           | IPC Service (Samba 3.0.20-Debian) |
| `IPC$`   | IPC   | C:\tmp                    | **READ/WRITE** | IPC Service (Samba 3.0.20-Debian) |
| `opt`    | Disco | C:\tmp                    | none           | —                                 |
| `print$` | Disco | C:\var\lib\samba\printers | none           | Printer Drivers                   |
| `tmp`    | Disco | C:\tmp                    | **READ/WRITE** | "oh noes!"                        |

Lo más grave es el share **`tmp`**: cualquiera puede leer y escribir en él sin credenciales. Se podrían subir ficheros al servidor y, junto con la versión vulnerable Samba 3.0.20, es un vector claro de ataque. Además `IPC$` admite sesiones nulas, que permiten enumerar el servidor por RPC.

**Usuarios (`smb-enum-users`):** el script no muestra resultados. En la captura se ve que llega a hacer `SAMR Connect4 → EnumDomains → LookupDomain METASPLOITABLE → OpenDomain → QueryDisplayInfo`, pero la respuesta a `QueryDisplayInfo` aparece como *Malformed Packet* y el script no puede listar las cuentas. Como alternativa se pueden enumerar los usuarios con `enum4linux -U $MIP` o con `rpcclient -U "" -N $MIP -c enumdomusers`.

**Enumeración con smbmap:**

- Sin credenciales: `nxc smb 192.168.100.20 -u '' -p '' --shares`
  ![Salida de nxc --shares sin credenciales: tmp con READ,WRITE, null session permitida y SMBv1 activo](img/10_NxcSharesAnon.png)
- Con credenciales: Metasploitable2 muestra en su propio banner de login las credenciales por defecto **`msfadmin` / `msfadmin`**, que también son válidas para SMB:
  `nxc smb 192.168.100.20 -u msfadmin -p msfadmin --shares`
  ![Salida de nxc --shares con msfadmin: lectura en print$ y opt, y share personal msfadmin con READ,WRITE](img/10_NxcSharesMsfadmin.png)
