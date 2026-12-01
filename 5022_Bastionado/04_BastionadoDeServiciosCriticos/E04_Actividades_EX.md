# E04. Bastionado de Web

_Módulo 2022. Bastionado de sistemas y redes_
_Hecho por Erjie Xia_
_23 de noviembre de 2026_

## Tabla de hallazgos

| Activo                                         | Fase | Evidencia                                                                       | Control que falla (UT)         | Corrección                                                                                                                                                  | ¿Reportable aquí?                                                                                                                   |
| ---------------------------------------------- | ---- | ------------------------------------------------------------------------------- | ------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| dev/test/staging/preview.admin `*.shopify.com` | 1    | Subdominios de desarrollo, pruebas y admin resuelven públicamente en DNS        | Reducción de superficie (2.4)  | Retirar los registros DNS sin uso y poner los entornos no productivos tras VPN / acceso Zero Trust o lista blanca de IP                                     | Dudoso: entra en `*.shopify.com`, pero que exista un subdominio no es una vulnerabilidad salvo que permita takeover o exponga datos |
| 23.227.38.33 (checkout.shopify.com)            | 2    | Shodan: puertos 2053, 2082, 2083, 2086, 2087, 8080, 8443, 8880 además de 80/443 | Reducción de superficie (2.4)  | En Cloudflare, regla WAF que bloquee todo puerto distinto de 80/443                                                                                         | No: son puertos estándar del proxy de Cloudflare (CPE `cloudflare`), no servicios del origen; es infraestructura de un tercero      |
| shopify.com                                    | 3    | SSL Labs: suites débiles (CBC / sin PFS) aceptadas en TLS 1.2                   | Servicios web · TLS seguro     | Dejar en TLS 1.2 solo suites ECDHE + AEAD, p. ej. `ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-CHACHA20-POLY1305:...` | Excluido: buenas prácticas de SSL/TLS sin ataque demostrable                                                                        |
| shopify.com                                    | 4    | securityheaders.com: sin `Content-Security-Policy`                              | Configuración del servidor web | `add_header Content-Security-Policy "default-src 'self'; frame-ancestors 'self'; ..." always;`                                                              | Excluido: cabeceras ausentes que no conducen directamente a una vulnerabilidad                                                      |
| shopify.com                                    | 4    | Sin `X-Frame-Options` ni `frame-ancestors`                                      | Configuración del servidor web | `frame-ancestors 'self'` en la CSP (o `X-Frame-Options: SAMEORIGIN`)                                                                                        | Dudoso: el clickjacking solo se paga si se demuestra sobre una página con acciones sensibles                                        |
| shopify.com                                    | 4    | Sin `Referrer-Policy` ni `Permissions-Policy`                                   | Configuración del servidor web | `Referrer-Policy: strict-origin-when-cross-origin` y `Permissions-Policy: camera=(), microphone=(), geolocation=()`                                         | Excluido: cabeceras ausentes sin impacto directo                                                                                    |

## Tres recomendaciones de bastionado

### 1. Sacar de internet los entornos no productivos (Fase 1)

Los subdominios `dev`, `test`, `staging` y `preview.admin` suelen tener software menos parcheado y controles más laxos que producción, y un CNAME huérfano permite un _subdomain takeover_. Es el riesgo más alto de la lista.

- **Registro DNS:** borrar los registros que ya no se usan (p. ej. `this-is-a-test-54543543534.shopify.com`) y revisar periódicamente que ningún CNAME apunte a un servicio dado de baja.
- **Regla de firewall / WAF (Cloudflare):** para los que se mantengan, exigir identidad o red corporativa antes de llegar al origen:

```text
(http.host in {"dev.shopify.com" "test.shopify.com" "preview.admin.shopify.com"}
 and not ip.src in $ips_corporativas) → Block
```

o, mejor, protegerlos con Cloudflare Access (Zero Trust) con SSO y MFA.

### 2. Añadir CSP con `frame-ancestors` y las cabeceras que faltan (Fase 4)

La CSP es la segunda barrera contra XSS e inyección de scripts de terceros, y `frame-ancestors` impide que otra web cargue las páginas en un `iframe` (clickjacking).

- **Línea de configuración (nginx, bloque `server` de shopify.com):**

```nginx
add_header Content-Security-Policy "default-src 'self'; script-src 'self' https://cdn.shopify.com; object-src 'none'; base-uri 'self'; frame-ancestors 'self'" always;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;
```

- Desplegar primero la CSP como `Content-Security-Policy-Report-Only` para ver qué se rompería sin bloquear nada, y pasar a modo bloqueo cuando no haya informes.

### 3. Quitar las suites débiles de TLS 1.2 (Fase 3)

Las suites CBC o sin _forward secrecy_ no son explotables hoy de forma práctica, pero bajan la nota y no aportan nada: todos los navegadores actuales negocian TLS 1.3 o ECDHE + AEAD.

- **Línea de configuración (nginx):**

```nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305;
ssl_prefer_server_ciphers off;
```

- Al terminar TLS en Cloudflare, el equivalente es _SSL/TLS → Edge Certificates → Minimum TLS Version 1.2_ y restringir las suites desde la API de Cloudflare (`ciphers`).

## Mini informe estilo bug bounty

**Conclusión: ninguno de los hallazgos es reportable tal y como está.** Todos son debilidades de bastionado, pero el programa solo paga vulnerabilidades con impacto demostrado, y las pruebas en pasivo no permiten demostrarlo:

| Hallazgo | Por qué no se reportaría |
| -------- | ------------------------ |
| Cabeceras ausentes (CSP, Referrer-Policy, Permissions-Policy) | Regla del programa: cabeceras ausentes que no conducen directamente a una vulnerabilidad |
| Cifrados débiles en TLS 1.2 | Regla del programa: buenas prácticas de SSL/TLS sin ataque práctico |
| Puertos 2053–8880 | Son del proxy de Cloudflare, infraestructura de un tercero fuera del programa |
| Subdominios dev/test/staging | Que un subdominio exista no es una vulnerabilidad; haría falta un takeover o datos expuestos |

El más cercano a ser reportable es la falta de protección contra clickjacking. Así quedaría el informe y por qué se cerraría:

- **Título:** Falta de protección contra clickjacking en shopify.com
- **Activo:** shopify.com (en alcance por `*.shopify.com`)
- **Pasos para verlo:**
  1. Analizar `https://shopify.com` en securityheaders.com con «Hide results» marcado.
  2. Comprobar que la respuesta no incluye `X-Frame-Options` ni la directiva `frame-ancestors` en una CSP.
- **Impacto:** una web maliciosa podría cargar la página en un `iframe` invisible y engañar al usuario para que haga clic en ella.
- **Corrección:** `Content-Security-Policy: frame-ancestors 'self'` (o `X-Frame-Options: SAMEORIGIN`).
- **Por qué se cerraría:** el programa excluye el clickjacking en páginas sin acciones sensibles. Para que contara habría que demostrarlo sobre una página con sesión iniciada que cambie algo (p. ej. un botón de borrar o de confirmar un pago), y eso implica iniciar sesión y montar una prueba de concepto, que las reglas de la actividad prohíben.
