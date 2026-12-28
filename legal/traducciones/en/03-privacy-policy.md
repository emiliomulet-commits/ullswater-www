> **DRAFT v0.1 · English translation of the Spanish master of 5 December 2026 · DO NOT PUBLISH.**
> Translation prepared with AI assistance on 6 December 2026, pending human and legal review. The Spanish master (`legal/borradores/03-privacidad.md`) prevails. It extends the current policy (`/privacy/`, version 2026-11) with the processing of the paid platform. Items marked **[REVISAR]** are pending. The technical conditions in section 6 (data in the EU) must be met **before** publishing this text: see the list in `legal/README.md`.

> **Nota de revisión (no publicar), 6 dic 2026 — estado real de los datos.** El texto afirma que los datos se alojan siempre en la UE y que no se usa ningún proveedor de IA sin garantía UE para datos de clientes. Hoy eso no es del todo cierto:
> - **Chat y leads:** desde el 5 dic 2026 se guardan en la D1 `ullswater-ai-ue` (jurisdicción UE). La D1 antigua `ullswater-ai` (primaria en Londres) sigue existiendo hasta que Emilio apruebe borrarla.
> - **Chat:** las preguntas se envían a la API de Claude de Anthropic en modo global (procesamiento fuera de la UE posible). Anthropic no ofrece inferencia UE en su API directa; la vía UE sería Amazon Bedrock con perfil `eu.`.
> - **Fichas:** se generan con la API global de Claude y con DeepSeek a través de Fluence, fuera de la UE. Solo procesan documentos públicos, pero si una petición de ficha llevara datos del cliente, también saldrían de la UE.
>
> Antes de publicar hay que elegir: (a) mover chat y fichas a una región UE, o (b) reescribir la sección 6 para declarar la transferencia internacional (Anthropic, EE. UU., con cláusulas contractuales tipo o Marco de Privacidad UE-EE. UU.) y quitar «siempre en la UE». La misma corrección afecta a la cláusula 13 de las Condiciones y al Aviso IA.

# Privacy Policy

**Version:** 2026-12 (draft)

## 1. Data controller

**Ullswater Investments S.L.**, tax ID (CIF) B10740942, Calle Costa Brava 15, 2º C, 28034 Madrid (Spain). Office: Calle Ramírez de Arellano 17, 28043 Madrid.
Privacy contact: eufunding@ullswaterinvestments.com. [REVISAR: consider a dedicated mailbox, e.g. privacidad@, and whether a data protection officer (DPO) is needed; with large-scale commercial scoring it could be required under art. 37 GDPR and art. 34 of the Spanish data protection act (LOPDGDD).]

This policy applies to www.ullswaterinvestments.com and its subdomains (calls, tenders, news, events and others), to the customer area and to the paid services.

## 2. What data we process, why, on what legal basis and for how long

| Processing | Data | Purpose | Legal basis (art. 6 GDPR) | Retention |
|---|---|---|---|---|
| **Customer account** | Work email, name, company, job title, country, language, version of the legal texts accepted | Opening and managing your account, signing in, sending you your briefs | Performance of a contract (6.1.b) | While the account is active and 1 year afterwards |
| **Purchases and invoicing** | Company name, tax ID or VAT number, VIES check result, billing address, plans and packs bought, amounts, dates, invoices | Charging, invoicing, meeting tax and accounting obligations | Legal obligation (6.1.c) and contract | 6 years (art. 30 Spanish Commercial Code; 4 years under tax law). When the account is closed, the email is unlinked from the accounting record |
| **Use of credits** | Briefs requested, credits used, returned and expired, claims | Providing the service, keeping the balance, resolving issues | Contract | Life of the account + 1 year (entries linked to invoices, 6 years) |
| **Chat with an account** | Questions, answers, page, date | Answering, keeping your plan's question counter | Contract | 12 months |
| **Chat without an account** | Question, answer, page, language, country, a random conversation code, technical data. No name, email or IP; any emails, phone numbers, ID numbers and bank accounts typed in are removed before storage | Answering and improving the service | Legitimate interest (6.1.f) | 12 months |
| **Chat usage limit** | Irreversible daily code derived from the IP address (the IP is not stored) | Preventing abuse | Legitimate interest | 2 days |
| **Free briefs without an account** | Verified email, language, date and version of the privacy policy accepted | Sending the requested brief | Consent (6.1.a) and the data subject's request | [REVISAR: current retention of `ficha_leads`] |
| **Commercial interest scoring** | Actions on the platform (briefs requested, questions, visits to the Enterprise page, purchases) converted into points | Identifying customers who may be interested in the Enterprise plan and offering them a meeting | Legitimate interest, with a simple right to object (section 4) | Each point, 90 days; the record of the action, 24 months |
| **Contacts and meetings** | Name, email, company, message | Replying and providing the services requested | Data subject's request and legitimate interest | Up to 24 months without activity |
| **Email alerts** | Email and keywords | Sending the weekly newsletter (double opt-in) | Consent | Until you unsubscribe |
| **Partner board and directory** | Organisation and contact details | Publishing reviewed requests and profiles | Consent | Until you withdraw it |
| **Event and webinar summaries and LinkedIn forms** | Name, email, organisation, job title, interests | Sending what was requested and, if you ticked the box, inviting or contacting you | Consent | Until you withdraw it or 24 months without activity |
| **Marketing communications to customers** | Account email | Informing you of platform updates similar to what you purchased | Art. 21.2 LSSI (existing customer), with an opt-out in each message | Until you unsubscribe |

[REVISAR: the Enterprise plan processes the customer's documents (accounts, reports, data on their team). In that case Ullswater is a **processor** and a separate data processing agreement is signed (art. 28 GDPR). It is not part of this policy.]

## 3. Commercial interest scoring (profiling)

To find out which customers may be interested in a meeting about the Enterprise plan, we add up points for certain actions on the platform. If the score goes over a threshold, we offer you an appointment or a member of the sales team calls you.

- This is commercial profiling **with no legal or similarly significant effects** on you (art. 22 GDPR): it does not decide prices, terms or access to the service.
- It does not use special-category data.
- You can **object** at any time from the customer area ("I do not want personalised commercial proposals") or by email. From then on, no more points are added and existing points are deleted.

[REVISAR: carry out and document the legitimate interest assessment (LIA) before switching on the scoring.]

## 4. Your rights

You can request **access** to your data, its **rectification**, **erasure**, **restriction** and **portability**, **object** to its processing and **withdraw your consent** at any time, by writing to eufunding@ullswaterinvestments.com or from the customer area. We reply within one month.

If you believe we have not handled your request properly, you can complain to the **Spanish Data Protection Agency** (www.aepd.es). If you live in Italy or Portugal, you can also complain to the **Garante per la protezione dei dati personali** (www.garanteprivacy.it) or the **Comissão Nacional de Proteção de Dados** (www.cnpd.pt).

## 5. Use of artificial intelligence

The chat assistant and the briefs use AI models. What you type in the chat is sent to the model to generate the answer. **AI providers do not use your data to train their models**, according to their commercial terms. Do not enter third parties' personal data or confidential information in the chat. More detail in the **Artificial Intelligence Notice**.

## 6. Where your data is and who processes it on our behalf

**Platform data is always hosted in the European Union.** We work with these processors, under a data processing agreement (art. 28 GDPR):

| Provider | Purpose | Data location |
|---|---|---|
| Cloudflare, Inc. | Network, security, database (D1), storage (R2), platform servers and fallback AI models (Workers AI) | Databases and storage under EU jurisdiction. [REVISAR técnico: the D1 `ullswater-ai` does not yet have EU jurisdiction; migrate it before publishing (chapter 5). Workers AI processes on Cloudflare's global network: confirm.] |
| Anthropic (Claude models) | Generating chat answers and briefs | [REVISAR técnico: confirm processing in an EU region, directly or through AWS Bedrock or Google Vertex in Frankfurt, before publishing] |
| Stripe Payments Europe, Ltd. (Ireland) | Payments, subscriptions, tax calculation (Stripe Tax), invoices | EU; Stripe may transfer data to the US under the EU-US Data Privacy Framework and standard contractual clauses |
| Resend | Sending verification and brief emails | [REVISAR técnico: set up Resend's EU region or change provider] |
| Google (Workspace) | Email, forms, lead tracking sheet and anonymous chat log | [REVISAR técnico: Google Workspace does not guarantee EU location unless the data regions option is used. With the "data always in the EU" policy, remove paying customers' data from Google Sheets or buy EU data regions] |
| Microsoft (Microsoft 365, Azure) | Meeting bookings (Outlook, Teams) and business intelligence dashboard (Azure SQL) | [REVISAR técnico: confirm EU region for Azure SQL] |
| LinkedIn | Contact forms and advertising on LinkedIn | Ireland / US with standard contractual clauses |
| GitHub | Hosting of the public pages (no customer data) | US, with standard contractual clauses |

> **Nota de revisión (no publicar):** fila de Cloudflare: la migración de la D1 a `ullswater-ai-ue` (jurisdicción UE) ya está hecha desde el 5 dic 2026; falta borrar la D1 antigua. Fila de Anthropic: hoy el chat y las fichas usan la API global, no una región UE. Ver la nota al inicio.

**We do not use, for customer data, any AI provider that does not guarantee processing in the EU.** In particular, the Fluence service (DeepSeek models) is used only to generate briefs from public documents, without customer data.

Some providers have their parent company in the US; where there is an international transfer, it is covered by the EU-US Data Privacy Framework (if the provider has joined it) or by the European Commission's standard contractual clauses.

We do not disclose data to third parties except where required by law (for example, to the Spanish Tax Agency).

## 7. Security

We apply appropriate technical and organisational measures: encryption in transit (HTTPS with HSTS), a content security policy (CSP), password-less sign-in by a link sent to your email, access logs and backups in the EU.

## 8. Changes

Each version of this policy is dated. If we make significant changes, we will tell you by email or when you next sign in to your account.
