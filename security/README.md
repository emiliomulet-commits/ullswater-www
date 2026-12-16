# CSP y HSTS de www, calls y tenders (mejora 81)

La Content-Security-Policy no la ponen estos repositorios: la añade Cloudflare con una regla de seguridad de contenido
(Security > Client-side security, antes Page Shield). Hoy la regla está en modo **Log**, por eso las páginas llevan la
cabecera `Content-Security-Policy-Report-Only`. El 11 de diciembre de 2026 pasa a modo **Allow**, que envía la cabecera
`Content-Security-Policy` y bloquea lo que no esté permitido.

La política vive en [`csp.json`](csp.json). Se cambia ahí, nunca solo en el panel de Cloudflare.

## Qué cambia respecto a la política actual

| Directiva | Se añade | Por qué |
|---|---|---|
| `script-src`, `connect-src`, `frame-src` | `https://checkout.stripe.com` | Stripe Checkout (capítulo 8, decidido). Son las directivas que Stripe publica para Checkout. |
| `form-action` | `https://checkout.stripe.com`, `https://billing.stripe.com` | El navegador también comprueba la redirección después de enviar un formulario al Worker de cuentas: compra y portal de cliente. |
| `connect-src`, `form-action` | `https://cuenta.ullswaterinvestments.com` | Acceso y cuenta con enlace mágico, en el Worker de cuentas de nuestro dominio (capítulo 5.2). |
| `form-action` | `www.`, `calls.` y `tenders.ullswaterinvestments.com` | El buscador con IA de www envía a calls (formulario `#ai-ask`). Con solo `'self'` ese envío se bloquearía al hacer obligatoria la política. |
| `base-uri`, `object-src` | `'self'`, `'none'` | Los mismos valores que tenders ya aplica en su `_headers`. |

Todo lo demás queda igual. `img-src` ya admite `https:`, así que los logotipos de Stripe no necesitan nada más.

Fuera de esta regla quedan news (no tiene CSP hoy) y las landings de proyectos (Cloudflare Pages, sin CSP).

## Comandos

```bash
python scripts/csp.py print                     # la cabecera en una línea
python scripts/csp.py check site                # páginas construidas: qué bloquearía la política
python scripts/csp.py check site-tenders --host site-tenders=tenders.ullswaterinvestments.com

# Cloudflare: necesita CLOUDFLARE_ZONE_ID y CLOUDFLARE_API_TOKEN con permiso "Page Shield" (o "Zone Settings Write")
python scripts/csp.py cloudflare                         # solo lectura: la regla actual y las diferencias
python scripts/csp.py cloudflare --apply --action log    # copia csp.json a la regla y la deja en informe
python scripts/csp.py cloudflare --apply --action allow  # la hace obligatoria
```

El mismo trabajo se puede lanzar desde GitHub: Actions > **CSP en Cloudflare** > Run workflow, con los secretos
`CLOUDFLARE_ZONE_ID` y `CLOUDFLARE_CSP_TOKEN`. Por defecto solo lee.

`check` también corre en cada build de www como aviso: no para el despliegue, pero deja en el log cualquier recurso nuevo
que la política bloquearía.

## Calendario

1. **Ahora**: fusionar el PR. Aplicar `csp.json` a la regla **en modo Log** (`--apply --action log`). No bloquea nada.
2. **Del 6 al 10 de diciembre**: revisar en Cloudflare > Client-side security > Violations que no aparece nada propio.
3. **11 de diciembre**: `--apply --action allow`. Comprobar en el navegador que las páginas llevan `Content-Security-Policy`
   y que el chat, el buscador, Turnstile y la reserva de reunión funcionan. Capturas de antes y después al registro.
4. **HSTS**, cuando la CSP lleve unos días sin incidencias: SSL/TLS > Edge Certificates > HTTP Strict Transport Security,
   `max-age` de 1 día, sin `includeSubDomains` y sin `preload`. Se alarga a 6 meses y luego a 1 año cuando todos los
   subdominios sirvan HTTPS sin errores. `preload` es difícil de deshacer: solo con decisión expresa.

## Cómo deshacer

`--apply` imprime el valor anterior de la regla antes de cambiarla. Para volver atrás: `--action log` (deja de bloquear al
momento) o pegar el valor anterior en la regla desde el panel.
