# Traducciones EN, IT y PT de los textos legales · BORRADOR

> **Estado: traducción v0.1 (6 de diciembre de 2026) del borrador español v0.1 del 5 de diciembre. NO PUBLICAR.**
> Hechas con ayuda de IA. Antes de usarlas, cada una necesita revisión de una persona nativa y de un abogado (idealmente uno de Italia y otro de Portugal para su versión). `scripts/build.py` no lee esta carpeta: hacer merge no publica nada.

| # | Español (original, prevalece) | Inglés | Italiano | Portugués (de Portugal) |
|---|---|---|---|---|
| 1 | [Condiciones](../borradores/01-condiciones-contratacion.md) | [Terms and Conditions](en/01-terms-and-conditions.md) | [Condizioni generali](it/01-condizioni-generali.md) | [Condições gerais](pt/01-condicoes-gerais.md) |
| 2 | [Aviso legal](../borradores/02-aviso-legal.md) | [Legal Notice](en/02-legal-notice.md) | [Note legali](it/02-note-legali.md) | [Aviso legal](pt/02-aviso-legal.md) |
| 3 | [Privacidad](../borradores/03-privacidad.md) | [Privacy Policy](en/03-privacy-policy.md) | [Informativa privacy](it/03-informativa-privacy.md) | [Política de privacidade](pt/03-politica-privacidade.md) |
| 4 | [Cookies](../borradores/04-cookies.md) | [Cookie Policy](en/04-cookie-policy.md) | [Cookie policy](it/04-cookie-policy.md) | [Política de cookies](pt/04-politica-cookies.md) |
| 5 | [Aviso IA](../borradores/05-aviso-ia.md) | [AI Notice](en/05-ai-notice.md) | [Informativa IA](it/05-informativa-ia.md) | [Aviso IA](pt/05-aviso-ia.md) |

## Cómo están hechas

- Traducción fiel del borrador español. No se ha cambiado ninguna condición de negocio.
- Las marcas **[REVISAR]** y **[PENDIENTE]** se conservan en español en todas las versiones, con el texto de dentro traducido, para poder buscarlas igual en los cuatro idiomas. Cada archivo tiene el mismo número de marcas que su original.
- Las notas añadidas van en bloques de cita marcados **«Nota IT»**, **«Nota PT»** o **«Nota de revisión»**, en español y con «(no publicar)». Hay que quitarlas antes de pasar los textos al generador.
- Únicos cambios de contenido, señalados con nota: en la cláusula 3.4 de las condiciones IT y PT se cita la norma de consumo local (Codice del consumo; Decreto-Lei 24/2014) en lugar de «normas equivalentes»; y en la fila de comunicaciones comerciales de la privacidad IT y PT se añade la norma local de «soft spam» (art. 130.4 Codice privacy; art. 13.º-A.3 Lei 41/2004).
- Portugués de Portugal (no de Brasil). Italiano y portugués con trato de usted («lei», «o senhor» implícito), como el español.
- El original dice que las condiciones se publican en español, italiano y portugués. Si se publica también la inglesa, añadirla a la cláusula 15.1 o presentarla como traducción de cortesía.

## Lo más importante para el abogado

### 1. Datos fuera de la UE (afecta a los cuatro idiomas, también al español)

La privacidad (sección 6), las condiciones (cláusula 13) y el aviso IA dicen que los datos están siempre en la UE y que ningún proveedor de IA trata datos de clientes fuera de la UE. A 6 dic 2026:

- Chat y leads ya se guardan en la D1 `ullswater-ai-ue` (jurisdicción UE) desde el 5 dic. La D1 antigua sigue existiendo hasta que Emilio apruebe borrarla.
- Las preguntas del chat van a la API de Claude en modo global, fuera de la UE.
- Las fichas se generan con la API global de Claude y con DeepSeek vía Fluence, fuera de la UE (solo documentos públicos).

Hay que elegir antes de publicar: mover chat y fichas a una región UE, o declarar la transferencia internacional y quitar «siempre en la UE».

### 2. Italia: cláusulas «vessatorie» (art. 1341-1342 c.c.)

La Cassazione (ord. 20 junio 2026, n. 20945) ha dicho que, también entre empresas y en contratos en línea, una casilla de aceptación no sirve para aprobar específicamente las cláusulas onerosas. Vale una firma electrónica simple referida a esas cláusulas, por ejemplo un código OTP. Sin ella, esas cláusulas (limitación de responsabilidad, renovación tácita, foro, modificaciones unilaterales…) no valen frente al cliente italiano. En la cláusula 15 de la versión IT hay una lista de cláusulas y un texto propuesto para un paso de aprobación con OTP en el pago para clientes italianos.

Además, la Ley italiana 132/2025 (art. 13) obliga a los profesionales intelectuales a informar a sus clientes del uso de IA. Relevante sobre todo para el plan Enterprise.

### 3. Portugal: cláusulas contractuales generales (Decreto-Lei 446/85)

Se aplica también entre empresas. Exige comunicar las condiciones completas antes de contratar y aclararlas (si no, quedan excluidas). Prohíbe en todo caso limitar la responsabilidad por dolo o culpa grave (ya salvado en 11.4) y, según el caso, un foro con graves inconvenientes para el cliente sin justificación (art. 19.º g): Madrid para un pequeño cliente portugués podría caer ahí.

### 4. Ley y foro españoles para clientes IT y PT

Entre empresas, la ley española es válida (Roma I, art. 3) y el foro de Madrid se rige por Bruselas I bis, art. 25. Los riesgos están en los puntos 2 y 3. Recomendación general: enviar las condiciones en PDF con el email de confirmación de compra, para que el cliente tenga un registro duradero.

## Fuentes consultadas para las notas

- Cassazione, ord. 20945/2026, resumida en [EC News](https://www.ecnews.it/legale/diritto-civile/obbligazioni-e-contratti/clausole-vessatorie-nei-contratti-telematici-b2b-la-mera-flaggatura-non-vale-come-specifica-approvazione/).
- Ley 132/2025, art. 13, resumida por [Assolombarda](https://www.assolombarda.it/servizi/diritto-di-impresa/informazioni/intelligenza-artificiale-art-50-ai-act-e-art-13-legge-132-2025-a-confronto).
- Decreto-Lei 446/85 en [PGD Lisboa](https://www.pgdlisboa.pt/leis/lei_print_articulado.php?nid=837&tabela=leis).
- El resto (Codice privacy art. 130, Lei 41/2004, Lei 58/2019, CIVA, Roma I, Bruselas I bis) es conocimiento general, sin comprobar hoy en la fuente: que lo confirme el abogado.
