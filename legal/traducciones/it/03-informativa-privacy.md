> **BOZZA v0.1 · Traduzione italiana dell'originale spagnolo del 5 dicembre 2026 · NON PUBBLICARE.**
> Traduzione preparata con l'aiuto dell'IA il 6 dicembre 2026, in attesa di revisione umana e legale. Prevale l'originale spagnolo (`legal/borradores/03-privacidad.md`). Amplia l'informativa attuale (`/privacy/`, versione 2026-11) con i trattamenti della piattaforma a pagamento. I punti **[REVISAR]** sono in sospeso. Le condizioni tecniche della sezione 6 (dati nell'UE) devono essere soddisfatte **prima** di pubblicare questo testo: si veda l'elenco in `legal/README.md`.

> **Nota de revisión (no publicar), 6 dic 2026 — estado real de los datos.** El texto afirma que los datos se alojan siempre en la UE y que no se usa ningún proveedor de IA sin garantía UE para datos de clientes. Hoy eso no es del todo cierto:
> - **Chat y leads:** desde el 5 dic 2026 se guardan en la D1 `ullswater-ai-ue` (jurisdicción UE). La D1 antigua `ullswater-ai` (primaria en Londres) sigue existiendo hasta que Emilio apruebe borrarla.
> - **Chat:** las preguntas se envían a la API de Claude de Anthropic en modo global (procesamiento fuera de la UE posible).
> - **Fichas:** se generan con la API global de Claude y con DeepSeek a través de Fluence, fuera de la UE. Solo procesan documentos públicos.
>
> Antes de publicar: o se mueven chat y fichas a una región UE, o se reescribe la sección 6 para declarar la transferencia internacional (Anthropic, EE. UU.) y se quita «sempre nell'UE».
>
> **Notas IT (no publicar):**
> - En Italia, junto al RGPD, rige el Codice privacy (D.Lgs. 196/2003, modificado por el D.Lgs. 101/2018). Ullswater no tiene establecimiento en Italia: la autoridad principal es la AEPD (ventanilla única, art. 56 RGPD), pero el cliente italiano puede reclamar ante el Garante, como ya dice la sección 4.
> - Comunicaciones comerciales a clientes: el equivalente italiano del art. 21.2 LSSI es el art. 130, apartado 4, del Codice privacy («soft spam»): se puede usar el email de un cliente que compró, para productos o servicios análogos, si se le informó al recoger el dato y puede oponerse en cada envío. La fila correspondiente cita esa norma para Italia.
> - Puntuación comercial: el Garante es estricto con el perfilado con fines comerciales. Conviene tener hecha la evaluación de interés legítimo (LIA) antes de aplicarla a clientes italianos.

# Informativa privacy

**Versione:** 2026-12 (bozza)

## 1. Titolare del trattamento

**Ullswater Investments S.L.**, codice fiscale (CIF) B10740942, Calle Costa Brava 15, 2º C, 28034 Madrid (Spagna). Ufficio: Calle Ramírez de Arellano 17, 28043 Madrid.
Contatto per la privacy: eufunding@ullswaterinvestments.com. [REVISAR: valutare una casella dedicata, ad es. privacidad@, e se serve un responsabile della protezione dei dati (DPO); con il punteggio commerciale su larga scala potrebbe essere obbligatorio ai sensi dell'art. 37 GDPR e dell'art. 34 della legge spagnola sulla protezione dei dati (LOPDGDD).]

La presente informativa si applica a www.ullswaterinvestments.com e ai relativi sottodomini (calls, tenders, news, events e altri), all'area clienti e ai servizi a pagamento.

## 2. Quali dati trattiamo, per quali finalità, con quale base giuridica e per quanto tempo

| Trattamento | Dati | Finalità | Base giuridica (art. 6 GDPR) | Conservazione |
|---|---|---|---|---|
| **Account cliente** | Email di lavoro, nome, impresa, ruolo, Paese, lingua, versione dei testi legali accettati | Aprire e gestire l'account, accedere, inviarle le schede | Esecuzione del contratto (6.1.b) | Finché l'account è attivo e 1 anno dopo |
| **Acquisti e fatturazione** | Ragione sociale, codice fiscale o partita IVA, esito della verifica VIES, indirizzo di fatturazione, piani e pacchetti acquistati, importi, date, fatture | Incassare, fatturare, adempiere agli obblighi fiscali e contabili | Obbligo legale (6.1.c) e contratto | 6 anni (art. 30 del Codice di commercio spagnolo; 4 anni per la normativa tributaria). Alla chiusura dell'account, l'email viene scollegata dalla registrazione contabile |
| **Uso dei crediti** | Schede richieste, crediti usati, restituiti e scaduti, reclami | Prestare il servizio, gestire il saldo, risolvere problemi | Contratto | Durata dell'account + 1 anno (le registrazioni legate a fatture, 6 anni) |
| **Chat con account** | Domande, risposte, pagina, data | Rispondere, gestire il contatore di domande del piano | Contratto | 12 mesi |
| **Chat senza account** | Domanda, risposta, pagina, lingua, Paese, un codice casuale di conversazione, dati tecnici. Senza nome, email né IP; email, numeri di telefono, documenti d'identità e conti bancari eventualmente scritti vengono eliminati prima della conservazione | Rispondere e migliorare il servizio | Legittimo interesse (6.1.f) | 12 mesi |
| **Limite d'uso della chat** | Codice giornaliero irreversibile derivato dall'IP (l'IP non viene conservato) | Prevenire abusi | Legittimo interesse | 2 giorni |
| **Schede gratuite senza account** | Email verificata, lingua, data e versione dell'informativa accettata | Inviare la scheda richiesta | Consenso (6.1.a) e richiesta dell'interessato | [REVISAR: termine attuale di `ficha_leads`] |
| **Punteggio di interesse commerciale** | Azioni sulla piattaforma (schede richieste, domande, visite alla pagina Enterprise, acquisti) convertite in punti | Individuare i clienti a cui può interessare il piano Enterprise e proporre loro un incontro | Legittimo interesse, con diritto di opposizione semplice (sezione 4) | Ogni punto, 90 giorni; la registrazione dell'azione, 24 mesi |
| **Contatti e riunioni** | Nome, email, impresa, messaggio | Rispondere e prestare i servizi richiesti | Richiesta dell'interessato e legittimo interesse | Fino a 24 mesi senza attività |
| **Avvisi via email** | Email e parole chiave | Inviare la newsletter settimanale (doppia conferma) | Consenso | Fino alla cancellazione |
| **Bacheca dei partner e directory** | Dati dell'organizzazione e del referente | Pubblicare richieste e profili verificati | Consenso | Fino alla revoca |
| **Sintesi di eventi, webinar e moduli LinkedIn** | Nome, email, organizzazione, ruolo, interessi | Inviare quanto richiesto e, se lo ha indicato, invitarla o contattarla | Consenso | Fino alla revoca o 24 mesi senza attività |
| **Comunicazioni commerciali ai clienti** | Email dell'account | Informare su novità della piattaforma simili a quanto acquistato | Art. 21.2 LSSI e art. 130, comma 4, Codice privacy (cliente esistente), con possibilità di opporsi in ogni invio | Fino all'opposizione |

[REVISAR: il piano Enterprise tratta documenti del cliente (bilanci, relazioni, dati del suo personale). In tal caso Ullswater è **responsabile del trattamento** e si firma un accordo separato (art. 28 GDPR). Non rientra nella presente informativa.]

## 3. Punteggio di interesse commerciale (profilazione)

Per capire a quali clienti può interessare un incontro sul piano Enterprise, sommiamo punti per alcune azioni sulla piattaforma. Se il punteggio supera una soglia, le proponiamo un appuntamento oppure la chiama una persona del team commerciale.

- È una profilazione commerciale **senza effetti giuridici né effetti analoghi** nei suoi confronti (art. 22 GDPR): non determina prezzi, condizioni né l'accesso al servizio.
- Non utilizza dati appartenenti a categorie particolari.
- Può **opporsi** in qualsiasi momento dall'area clienti («Non desidero proposte commerciali personalizzate») o via email. Da quel momento non si sommano più punti e quelli esistenti vengono cancellati.

[REVISAR: effettuare e documentare il bilanciamento del legittimo interesse (LIA) prima di attivare il punteggio.]

## 4. I suoi diritti

Può chiedere l'**accesso**, la **rettifica**, la **cancellazione**, la **limitazione** e la **portabilità** dei suoi dati, **opporsi** al loro trattamento e **revocare il consenso** in qualsiasi momento, scrivendo a eufunding@ullswaterinvestments.com o dall'area clienti. Rispondiamo entro un mese.

Se ritiene che non abbiamo gestito correttamente la sua richiesta, può presentare reclamo all'**Agencia Española de Protección de Datos** (www.aepd.es). Se risiede in Italia o in Portogallo, anche al **Garante per la protezione dei dati personali** (www.garanteprivacy.it) o alla **Comissão Nacional de Proteção de Dados** (www.cnpd.pt).

## 5. Uso dell'intelligenza artificiale

L'assistente di chat e le schede usano modelli di IA. Ciò che scrive nella chat viene inviato al modello per generare la risposta. **I fornitori di IA non usano i suoi dati per addestrare i propri modelli**, secondo le loro condizioni commerciali. Non scriva nella chat dati personali di terzi né informazioni riservate. Maggiori dettagli nell'**Informativa sull'intelligenza artificiale**.

## 6. Dove si trovano i suoi dati e chi li tratta per nostro conto

**I dati della piattaforma sono sempre ospitati nell'Unione europea.** Lavoriamo con questi responsabili del trattamento, con un accordo ai sensi dell'art. 28 GDPR:

| Fornitore | Per che cosa | Ubicazione dei dati |
|---|---|---|
| Cloudflare, Inc. | Rete, sicurezza, database (D1), archiviazione (R2), server della piattaforma e modelli di IA di riserva (Workers AI) | Database e archiviazione con giurisdizione UE. [REVISAR técnico: il D1 `ullswater-ai` non ha ancora giurisdizione UE; migrarlo prima di pubblicare (capitolo 5). Workers AI elabora sulla rete globale di Cloudflare: confermare.] |
| Anthropic (modelli Claude) | Generare le risposte della chat e le schede | [REVISAR técnico: confermare l'elaborazione in una regione UE, direttamente o tramite AWS Bedrock o Google Vertex a Francoforte, prima di pubblicare] |
| Stripe Payments Europe, Ltd. (Irlanda) | Pagamenti, abbonamenti, calcolo delle imposte (Stripe Tax), fatture | UE; Stripe può trasferire dati negli USA in base al Data Privacy Framework UE-USA e alle clausole contrattuali tipo |
| Resend | Invio delle email di verifica e delle schede | [REVISAR técnico: configurare la regione UE di Resend o cambiare fornitore] |
| Google (Workspace) | Email, moduli, foglio di monitoraggio dei lead e registro anonimo della chat | [REVISAR técnico: Google Workspace non garantisce l'ubicazione nell'UE salvo con l'opzione delle regioni di dati. Con la politica «dati sempre nell'UE», togliere da Google Sheets i dati dei clienti paganti o acquistare le regioni di dati UE] |
| Microsoft (Microsoft 365, Azure) | Prenotazione di riunioni (Outlook, Teams) e cruscotto di business intelligence (Azure SQL) | [REVISAR técnico: confermare la regione UE di Azure SQL] |
| LinkedIn | Moduli di contatto e pubblicità su LinkedIn | Irlanda / USA con clausole contrattuali tipo |
| GitHub | Hosting delle pagine pubbliche (senza dati dei clienti) | USA, con clausole contrattuali tipo |

> **Nota de revisión (no publicar):** fila de Cloudflare: la D1 ya está migrada a `ullswater-ai-ue` desde el 5 dic 2026; falta borrar la antigua. Fila de Anthropic: hoy chat y fichas usan la API global, no una región UE.

**Per i dati dei clienti non usiamo alcun fornitore di IA che non garantisca il trattamento nell'UE.** In particolare, il servizio Fluence (modelli DeepSeek) è usato solo per generare schede a partire da documenti pubblici, senza dati dei clienti.

Alcuni fornitori hanno la società madre negli USA; quando vi è un trasferimento internazionale, esso si basa sul Data Privacy Framework UE-USA (se il fornitore vi aderisce) o sulle clausole contrattuali tipo della Commissione europea.

Non comunichiamo dati a terzi salvo obbligo di legge (ad esempio, all'Agenzia tributaria spagnola).

## 7. Sicurezza

Applichiamo misure tecniche e organizzative adeguate: cifratura in transito (HTTPS con HSTS), politica di sicurezza dei contenuti (CSP), accesso tramite link inviato all'email senza password, registro degli accessi e copie di backup nell'UE.

## 8. Modifiche

Ogni versione della presente informativa è datata. Se apportiamo modifiche rilevanti, gliele comunicheremo via email o al suo accesso all'account.
