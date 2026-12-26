> **BORRADOR v0.1 · 5 de diciembre de 2026 · NO PUBLICAR.**
> Inventario hecho a partir del código de ullswater-www y ullswater-calls el 5 dic 2026. Antes de publicar, comprobar en el navegador (pestaña Aplicación) que no hay más cookies, también en el área de cliente y en el pago.

# Política de cookies

**Versión:** 2026-12 (borrador)

## 1. Qué usamos

Las webs de Ullswater **no usan cookies de publicidad, de analítica ni de seguimiento**, ni propias ni de terceros. Solo usamos cookies y almacenamiento local **técnicos o de preferencia**, necesarios para que la web funcione o para recordar una opción que usted ha elegido. Según el artículo 22.2 de la LSSI y la Guía sobre el uso de las cookies de la AEPD, estas cookies están exentas de consentimiento, por lo que **no mostramos banner de cookies**. [REVISAR: ver nota sobre `ucc`.]

Las fuentes tipográficas se sirven desde nuestro propio dominio: no se carga Google Fonts ni otro servicio externo de fuentes.

## 2. Lista

| Nombre | Tipo | Quién la pone | Para qué | Duración |
|---|---|---|---|---|
| `ulang` | Cookie de preferencia | Ullswater (dominio .ullswaterinvestments.com) | Recordar el idioma que usted ha elegido (ES, EN, IT o PT) en todas nuestras webs | 1 año |
| `ucc` | Cookie técnica | Ullswater (dominio .ullswaterinvestments.com) | Guardar el país desde el que visita (obtenido de Cloudflare) para mostrarle la web en su idioma sin consultarlo en cada página. No guarda la IP | 7 días |
| `uaa-s`, `uaa-h`, `uaa-g`, `aeu-h` | Almacenamiento de sesión del navegador | Ullswater | Mantener la conversación del asistente de IA mientras la pestaña está abierta | Se borra al cerrar la pestaña |
| `uaa-x` | Almacenamiento local del navegador | Ullswater | Llevar la conversación del asistente de IA a la página siguiente cuando usted sale de ella (las últimas 12 preguntas y respuestas y un código aleatorio de conversación) | Se borra al leerse en la página siguiente; se ignora pasados 2 minutos |
| [PENDIENTE] cookie de sesión del área de cliente | Cookie técnica | Ullswater | Mantener la sesión iniciada en su cuenta | [PENDIENTE: p. ej. 30 días] |
| `__cf_bm` y similares | Cookie técnica | Cloudflare (nuestro proveedor de red y seguridad) | Distinguir personas de bots y proteger la web frente a ataques | 30 minutos |
| Cookies de Stripe (`__stripe_mid`, `__stripe_sid`, etc.) | Cookies técnicas de seguridad del pago | Stripe, solo en la página de pago de Stripe (checkout.stripe.com) | Prevenir el fraude en el pago | Según la política de Stripe |

[REVISAR técnico: confirmar si Cloudflare pone `__cf_bm` o `cf_clearance` en nuestros dominios (depende de la configuración de Bot Management o del desafío de Turnstile). Si el pago usa Stripe Checkout alojado, Stripe solo pone cookies en su dominio, no en el nuestro.]

**Nota para el abogado sobre `ucc`.** Se fija sin que el usuario haga nada, a partir del país que devuelve Cloudflare, para elegir el idioma. Lo consideramos técnica (personalización del idioma por la ubicación, que la Guía de la AEPD trata como exenta cuando sirve para prestar el servicio solicitado). Si el abogado no lo comparte, la alternativa es no guardarla y consultar el país en cada visita.

## 3. Cómo borrarlas o bloquearlas

Puede borrar o bloquear las cookies desde la configuración de su navegador. Si bloquea las cookies técnicas, la web puede no recordar su idioma ni su sesión.

## 4. Cambios

Si en el futuro añadimos cookies que requieran consentimiento (por ejemplo, de analítica), lo pediremos antes de usarlas mediante un banner y actualizaremos esta política.
