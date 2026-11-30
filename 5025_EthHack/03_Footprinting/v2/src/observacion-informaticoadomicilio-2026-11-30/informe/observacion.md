# Observación de la presencia pública de informaticoadomicilio.com

Fecha: 2026-11-30 (16:32–17:19 EST, UTC−5). Entorno: Kali Linux.
Método: Firefox 153.5.1esr, consultas DNS puntuales con dig 9.20.30, WHOIS filtrado, curl 8.23.0 y OpenSSL. Reloj de Kali sincronizado por NTP (`System clock synchronized: yes`).

## Resultados

1. DNS: informaticoadomicilio.com A 75.2.60.5; <www.informaticoadomicilio.com> A 75.2.60.5 (registro A propio, sin CNAME). No se obtuvo AAAA en ninguno de los dos nombres.
2. DNS y correo: cinco NS de cdmon (ns1, ns2 y ns3.cdmon.net; ns4.cdmondns-01.org; ns5.cdmondns-01.com). MX 10 mail.informaticoadomicilio.com (134.0.12.107), una IP distinta de la web. SPF observado: v=spf1 include:\_spf.srv.cat ~all. DMARC: v=DMARC1; p=quarantine; aspf=s; adkim=r. CAA sin registros (NOERROR sin respuesta). El TXT incluye además una verificación de Google Search Console y dos cadenas opacas sin prefijo.
3. Registro: WHOIS mostró el registrador 10DENCEHISPAHARD, S.L (cdmon), los mismos cinco servidores de nombres, alta el 2003-07-14, última actualización el 2015-03-19, estado ok y DNSSEC unsigned. Se guardaron campos técnicos seleccionados.
4. Web: <http://informaticoadomicilio.com/> y <https://www.informaticoadomicilio.com/> devolvieron 301 hacia <https://informaticoadomicilio.com/>; <http://www.informaticoadomicilio.com/> devolvió 301 hacia <https://www>., que a su vez redirige al dominio raíz. El destino final devolvió 200 en HEAD. Firefox abrió la portada y Contacto. El sitio presenta un servicio de reparación, mantenimiento y peritaje informático a domicilio en Madrid.
5. Tecnologías: Server anuncia Netlify (con `cache-status: "Netlify Edge"` y `x-nf-request-id`). El HTML trae recursos en `/assets/` con hash en el nombre, `rolldown-runtime-*.js`, `ssg-*.js`, `data-server-rendered="true"` e iconos Lucide; las fuentes están autoalojadas. La CSP nombra servicios externos: Supabase, Google Tag Manager/Analytics, Cloudflare Turnstile, YouTube, Vimeo, Google Maps y nanosystems.it. Son indicios públicos de componentes.
6. Cabeceras de seguridad: HSTS con max-age=31536000, includeSubDomains y preload; CSP con `object-src 'none'` y `frame-ancestors 'none'`; X-Frame-Options DENY; X-Content-Type-Options nosniff; Referrer-Policy, Permissions-Policy y COOP same-origin. La CSP mantiene `'unsafe-inline'` en `style-src`.
7. HTTPS: TLS 1.3 (TLS_AES_128_GCM_SHA256, X25519) con validación correcta en OpenSSL. Let's Encrypt YE1, cadena hasta ISRG Root X2; clave ECDSA P-256. Nombres informaticoadomicilio.com y <www.informaticoadomicilio.com> (sin comodín); vigencia 2026-10-30 a 2027-01-28 UTC.

## Incertidumbres

- Versiones instaladas y estado de parches.
- Entrega efectiva de correo a un buzón del dominio.
- Configuración TLS completa: solo se observó la versión y el cifrado negociados.

## Comprobaciones propuestas para otra fase autorizada

- Contrastar los indicios de Netlify, Supabase y Vite con el inventario interno.
- Revisar con una herramienta autorizada las versiones y cifrados TLS aceptados, y evaluar la CSP para retirar orígenes sin uso.

Evidencias: evidencias/dns-_.txt, http-_.txt, registro.txt, portada.html, tecnologias.txt, tls.txt y certificado.txt. Bitacora: notas/bitacora.txt.
