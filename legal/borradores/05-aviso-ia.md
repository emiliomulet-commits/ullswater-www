> **BORRADOR v0.1 · 5 de diciembre de 2026 · NO PUBLICAR.**
> Responde a las obligaciones de transparencia del artículo 50 del Reglamento (UE) 2024/1689 de inteligencia artificial (AI Act), aplicables desde el 2 de agosto de 2026. Incluye, al final, los textos cortos que deben aparecer en el chat y en las fichas.

# Aviso sobre inteligencia artificial

**Versión:** 2026-12 (borrador)

## 1. Dónde usamos IA

| Servicio | Qué hace la IA | Revisión humana |
|---|---|---|
| **Asistente de chat** | Responde preguntas sobre convocatorias de ayudas y licitaciones a partir de nuestra base de datos y de los documentos oficiales | No. Las respuestas son automáticas |
| **Fichas de convocatorias y licitaciones** (web y PDF) | Resume y ordena los documentos oficiales: requisitos, plazos, importes, criterios y bloque profesional | Por muestreo: una de cada cinco fichas en las primeras 200 de cada país; después, una de cada veinte |
| **Traducciones y resúmenes** de las webs | Traduce textos al español, italiano y portugués y resume convocatorias | Por muestreo |
| **Informes Enterprise** | Ayuda al consultor a preparar el informe | Sí. Cada informe lo revisa y firma un consultor de Ullswater |

Usamos modelos de propósito general de terceros, principalmente **Claude, de Anthropic**, y, como respaldo, modelos de código abierto ejecutados en Cloudflare Workers AI. [REVISAR: mantener esta lista igual que la de proveedores de la política de privacidad. Si se siguen generando fichas públicas con DeepSeek a través de Fluence, nombrarlo aquí también.]

## 2. Lo que debe saber

- **Habla con una IA.** El asistente de chat es un sistema de inteligencia artificial, no una persona. Se lo indicamos al abrirlo.
- **El contenido está generado con IA.** Las fichas y los resúmenes llevan la marca «Elaborada con IA» con la fecha. Los PDF lo indican también en sus metadatos.
- **Puede contener errores.** La IA puede equivocarse u omitir información, aunque trabaje con los documentos oficiales. **El documento oficial prevalece siempre.** Compruebe los plazos, importes y requisitos en la fuente enlazada antes de presentar una solicitud o una oferta.
- **No es asesoramiento.** Ni el chat ni las fichas son asesoramiento jurídico, fiscal ni técnico. Para un análisis de su caso concreto, hable con un consultor de Ullswater.
- **Sin decisiones automatizadas sobre usted.** La IA no decide si usted puede contratar, qué precio paga ni si obtiene una ayuda.
- **Sus datos no entrenan modelos.** Lo que escribe en el chat se envía al modelo solo para responderle; los proveedores no lo usan para entrenar sus modelos. No escriba datos personales de terceros ni información confidencial.

## 3. Cómo controlamos la calidad

- Las fichas se generan solo a partir de los documentos oficiales publicados y citan siempre la fuente y la fecha.
- Revisamos por muestreo las fichas generadas y corregimos los errores detectados.
- Si detecta un error, escríbanos a eufunding@ullswaterinvestments.com. Si tenía cuenta y usó un crédito, se lo devolvemos cuando aceptamos la reclamación (Condiciones de contratación, cláusula 8).
- El personal de Ullswater que revisa fichas e informes ha recibido formación en el uso de IA (art. 4 AI Act).

## 4. Clasificación según el AI Act

Ninguno de nuestros usos está en la lista de sistemas de alto riesgo del anexo III del Reglamento: el chat informa sobre convocatorias públicas y las fichas resumen documentos públicos. Nos aplican las obligaciones de transparencia del artículo 50 y de alfabetización del artículo 4, que cumplimos como se describe aquí. [REVISAR: confirmar la clasificación y el papel de Ullswater (proveedor del sistema de chat y de fichas que integra modelos de terceros, y responsable del despliegue).]

---

## Anexo. Textos cortos para la interfaz

Para el equipo técnico (capítulos 6 y 10). Traducir a EN, IT y PT tras la revisión.

**Al abrir el chat (fijo, encima de la caja de texto):**
> Asistente de IA. Las respuestas se generan automáticamente y pueden contener errores; compruebe siempre el documento oficial. No escriba datos personales ni confidenciales. [Más información](/aviso-ia/)

**En cada ficha (web, bajo el título):**
> Elaborada con IA a partir de los documentos oficiales · [fecha] · Revisión por muestreo · Prevalece el documento oficial

**Pie de cada página del PDF:**
> Ficha elaborada con inteligencia artificial por Ullswater Investments a partir de [fuente], datos a [fecha]. Informativa; no es asesoramiento. Prevalece el documento oficial: [enlace].

**Metadatos del PDF** (marcado legible por máquina, art. 50.2): campo `Producer`/`Creator` con «Ullswater · generado con IA» y una propiedad XMP `ullswater:ai-generated = true` con el modelo y la fecha. [REVISAR técnico: comprobar si el estándar de marcado del código de prácticas de la Comisión pide otro formato.]

**Informes Enterprise (portada):**
> Informe elaborado con ayuda de inteligencia artificial y revisado por [nombre], consultor de Ullswater Investments.

**En la casilla de aceptación del pago:**
> He leído y acepto las Condiciones de contratación (versión 2026-12) y declaro que contrato en nombre de una empresa o como profesional. Sé que las fichas se elaboran con IA y que prevalece siempre el documento oficial.
