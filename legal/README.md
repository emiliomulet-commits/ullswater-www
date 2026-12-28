# Textos legales de la plataforma de pago · BORRADORES

> **Estado: borrador v0.1 (5 de diciembre de 2026), pendiente de revisión por un abogado.**
> Nada de esta carpeta se publica en la web: `scripts/build.py` no la lee. Las páginas actuales `/legal/` y `/privacy/` siguen igual hasta que el texto revisado se pase al generador.

Base: capítulo 9 (legal y cumplimiento) del documento de especificación de la plataforma, el modelo de negocio aprobado el 5 dic 2026 y el código actual de `ullswater-www` y `ullswater-calls`.

| # | Texto | Archivo | Sustituye a |
|---|---|---|---|
| 1 | Condiciones generales de contratación (Básico 90 €/mes, packs 39/89/159 €, solo profesionales con NIF, ES/IT/PT, IVA con Stripe Tax) | [borradores/01-condiciones-contratacion.md](borradores/01-condiciones-contratacion.md) | nuevo |
| 2 | Aviso legal (LSSI) | [borradores/02-aviso-legal.md](borradores/02-aviso-legal.md) | `/legal/` |
| 3 | Política de privacidad (RGPD, datos en la UE) | [borradores/03-privacidad.md](borradores/03-privacidad.md) | `/privacy/` |
| 4 | Política de cookies | [borradores/04-cookies.md](borradores/04-cookies.md) | sección «Cookies» de `/privacy/` |
| 5 | Aviso sobre IA (AI Act, art. 50) + textos cortos para chat, fichas y PDF | [borradores/05-aviso-ia.md](borradores/05-aviso-ia.md) | nuevo |

El contrato Enterprise y el contrato de encargo del tratamiento para Enterprise quedan fuera: se negocian aparte.

## Preguntas para el abogado

1. **Solo profesionales.** ¿Basta validar NIF/VIES + declaración expresa en la casilla de pago para excluir el régimen de consumidores (y el desistimiento), también con autónomos? (Condiciones 3)
2. **Clientes de Italia y Portugal.** ¿Son válidas la ley española, los tribunales de Madrid y la prevalencia del texto en español para clientes empresa de IT y PT? ¿Hay alguna norma imperativa local a tener en cuenta (p. ej. cláusulas vejatorias, arts. 1341-1342 del Código Civil italiano, que exigen doble firma de ciertas cláusulas)? (Condiciones 15)
3. **Limitación de responsabilidad.** Tope por ficha (valor del crédito) y tope anual (lo pagado en 12 meses). ¿Cuál dejamos? (Condiciones 11)
4. **Créditos.** ¿Hay riesgo de que los créditos se consideren dinero electrónico o bono de varios usos? Redacción actual en Condiciones 5.1.
5. **Puntuación comercial (PQL).** ¿Interés legítimo con oposición sencilla es suficiente? ¿Hace falta evaluación de impacto o DPD? (Privacidad 3)
6. **Cookie `ucc`** (país para el idioma, 7 días): ¿exenta de consentimiento? (Cookies 2)
7. **AI Act.** Confirmar la clasificación (no alto riesgo) y el papel de Ullswater como proveedor del sistema de chat y de fichas. (Aviso IA 4)
8. **Comunicaciones a clientes** por el art. 21.2 LSSI: ¿cubre Italia y Portugal?

## Decisiones de negocio pendientes (Emilio)

- ¿Los precios se publican sin IVA? (borrador: sí, sin IVA)
- ¿Los créditos de packs se pueden gastar tras cancelar el plan Básico? (borrador: sí, hasta su caducidad)
- ¿Reembolso voluntario de créditos de pack no usados en 14 días? (borrador: sí, opcional)
- ¿Plazo para reclamar un error en una ficha? (borrador: 7 días)
- ¿Varios usuarios por cuenta en el plan Básico?
- ¿Qué hacer con clientes de otros países de la UE?
- Plazo de reintentos de cobro y plazo de respuesta a reclamaciones.
- ¿Añadir teléfono al aviso legal? ¿Buzón propio para privacidad?

## Requisitos técnicos antes de publicar la privacidad

La política dice «datos siempre en la UE». Para que sea cierto hay que cerrar antes:

- [x] Migrar la D1 `ullswater-ai` (leads, ficha_leads, preguntas) a una base con jurisdicción UE (capítulo 5). Hecho el 5 dic 2026: `ullswater-ai-ue` (ullswater-calls#74). Falta borrar la D1 antigua.
- [ ] Crear la D1 de cuentas con jurisdicción UE.
- [ ] Confirmar el procesamiento de Claude en región UE (API de Anthropic, Bedrock o Vertex en Fráncfort). A 6 dic 2026 el chat y las fichas usan la API global de Claude (fuera de la UE): o se migran, o la privacidad debe declarar la transferencia.
- [ ] Configurar Resend en región UE o cambiar de proveedor de email.
- [ ] Decidir qué pasa con la hoja de Google Sheets del registro del chat y de leads (regiones de datos de Workspace o sacar los datos de clientes).
- [ ] Confirmar la región de Azure SQL (panel BI).
- [ ] No enviar datos de clientes a Fluence/DeepSeek. A 6 dic 2026 las fichas se siguen generando con DeepSeek vía Fluence (solo documentos públicos); nombrarlo en el aviso IA.
- [ ] Contratos de encargo (DPA) firmados o aceptados con cada proveedor de la tabla de la sección 6.
- [ ] Registro de actividades de tratamiento, una fila por tratamiento de la sección 2.

## Traducciones EN, IT y PT

Borradores en [traducciones/](traducciones/README.md), con notas sobre la legislación de Italia y Portugal. Pendientes de revisión humana y legal.

## Corrección ya detectada en la web actual

La política publicada en `/privacy/` dice «Fonts are loaded from Google Fonts», pero las fuentes ya se sirven desde nuestro dominio (`content/fonts/`). Se corrige al publicar la nueva versión.

## Después de la revisión

1. Pasar los textos revisados a `scripts/build.py` (o a archivos de contenido) como páginas `/es/condiciones/`, `/es/aviso-legal/`, `/es/privacidad/`, `/es/cookies/` y `/es/aviso-ia/`, con su versión EN/IT/PT. Las traducciones legales las debe revisar una persona, no solo la traducción automática del build.
2. Subir las constantes de versión (`PRIVACY_VERSION` en `worker-fichas`, `version_texto_legal` en `worker`) y guardar la versión de las condiciones aceptada en cada compra.
3. Enlazar los cinco textos en el pie de todas las webs y en el flujo de pago.
