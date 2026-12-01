# E04. Bastionado de Web

_Módulo 2022. Bastionado de sistemas y redes_
_Hecho por Erjie Xia_
_23 de noviembre de 2026_

## Fase 0 · Elige programa y lee el alcance (10 min)

| Plataforma | Programa (solo para ti) | Tipo (bounty / VDP) | Dominios en alcance |
| ---------- | ----------------------- | ------------------- | ------------------- |
| HackerOne  | shopify                 | bounty              | \*.shopify.com      |

Exclusiones:

- supplier-portal.shopifycloud.com
- shopifypartnerships.com
- shopifyevents.com
- shopify.photo
- Other
- livechat.shopify.com
- community.shopify.dev
- community.shopify.com
- cdn.shopify.com
- \*.email.shopify.com

## Fase 1 · Superficie: ¿qué tienen publicado?

Dev:

- <dotdev.shopify.com>
- <developers.shopify.com>
- <dev.shopify.com>

Test:

- <test.shopify.com>
- <this-is-a-test-54543543534.shopify.com>
- <unitestore.shopify.com>

Staging: muchos

Admin:

- <preview.admin.shopify.com>

## Fase 2 · Exposición: ¿qué puertos se ven?

``` json
{
    "cpes": ["cpe:/a:cloudflare:cloudflare"],
    "hostnames": ["themargoshop.com", "myshopify.com", "checkout.shopify.com"],"ip": "23.227.38.33",
    "ports": [80, 443, 2053, 2082, 2083, 2086, 2087, 8080, 8443, 8880],
    "tags": ["cdn", "pqc"],
    "vulns": []}
```

## Fase 3 · TLS

Nota global: A
Versiones de TLS: 1.2 y 1.3
Cifrados débiles: Cuenta con cifrados débiles del 1.2
HSTS: N/A
Caducidad del certificado: Miércoles 06 enero 2027 20:15:03 UTC (expira en 1 mes y 5 días)

## Fase 4 · Cabeceras de seguridad

¿Están HSTS, Content-Security-Policy, X-Content-Type-Options, X-Frame-Options o frame-ancestors, Referrer-Policy, Permissions-Policy?

Cuenta con HSTS y X-Content-Type-Options. No cuenta con Content-Security-Policy, X-Frame-Options, Referrer-Policy, ni Permissions-Policy

¿Se ve la versión del servidor en Server o X-Powered-By?

No se ven las versiones del servidor.

## Fase 5 · Correo

Las configuraciones SPF y DMARC son seguras. SPF solo permite emitir correos bajo tres servicios externos: google, zendesk y sendgrid; DMARC rechaza los correos que no fueran emitidos desde estos dominios.

## Tabla de hallazgos

| Activo | Fase | Evidencia | Control que falla  (UT) | Corrección | ¿Reportable aquí? |
| ------ | ---- | --------- | ----------------------- | ---------- | ----------------- |
|  |  |   |  |  |
