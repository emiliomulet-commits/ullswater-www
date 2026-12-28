> **BOZZA v0.1 · Traduzione italiana dell'originale spagnolo del 5 dicembre 2026 · NON PUBBLICARE.**
> Traduzione preparata con l'aiuto dell'IA il 6 dicembre 2026, in attesa di revisione umana e legale. Prevale l'originale spagnolo (`legal/borradores/05-aviso-ia.md`). Risponde agli obblighi di trasparenza dell'articolo 50 del Regolamento (UE) 2024/1689 sull'intelligenza artificiale (AI Act), applicabili dal 2 agosto 2026. In fondo si trovano i testi brevi da mostrare nella chat e nelle schede.

> **Nota IT (no publicar):** Italia tiene ley propia de IA, la Ley 132/2025 (en vigor desde el 10 oct 2025), con decretos de desarrollo de 2026. Lo que más afecta a Ullswater es el art. 13: los profesionales intelectuales que usan IA deben informar a sus clientes de forma clara, simple y completa. Para el plan Enterprise con clientes italianos, añadirlo a la carta de encargo y a la portada del informe (ya está previsto abajo). Para el chat y las fichas basta con el art. 50 del AI Act, que ya cubre este texto. Pedir al abogado italiano que confirme si los decretos de 2026 añaden algo para proveedores extranjeros.

# Informativa sull'intelligenza artificiale

**Versione:** 2026-12 (bozza)

## 1. Dove usiamo l'IA

| Servizio | Che cosa fa l'IA | Revisione umana |
|---|---|---|
| **Assistente di chat** | Risponde a domande su bandi di finanziamento e gare a partire dalla nostra banca dati e dai documenti ufficiali | No. Le risposte sono automatiche |
| **Schede di bandi e gare** (web e PDF) | Sintetizza e ordina i documenti ufficiali: requisiti, scadenze, importi, criteri e sezione professionale | A campione: una scheda su cinque tra le prime 200 di ogni Paese; poi, una su venti |
| **Traduzioni e sintesi** dei siti | Traduce testi in spagnolo, italiano e portoghese e sintetizza i bandi | A campione |
| **Report Enterprise** | Aiuta il consulente a preparare il report | Sì. Ogni report è rivisto e firmato da un consulente di Ullswater |

Usiamo modelli di uso generale di terzi, principalmente **Claude, di Anthropic**, e, come riserva, modelli open source eseguiti su Cloudflare Workers AI. [REVISAR: mantenere questo elenco uguale a quello dei fornitori dell'informativa privacy. Se le schede pubbliche continuano a essere generate con DeepSeek tramite Fluence, citarlo anche qui.]

> **Nota de revisión (no publicar):** a 6 dic 2026 las fichas sí se generan también con DeepSeek vía Fluence (y con la API global de Claude).

## 2. Che cosa deve sapere

- **Sta parlando con un'IA.** L'assistente di chat è un sistema di intelligenza artificiale, non una persona. Glielo indichiamo quando lo apre.
- **Il contenuto è generato con IA.** Le schede e le sintesi riportano la dicitura «Elaborata con IA» con la data. Anche i PDF lo indicano nei metadati.
- **Può contenere errori.** L'IA può sbagliare o omettere informazioni, anche lavorando sui documenti ufficiali. **Il documento ufficiale prevale sempre.** Verifichi scadenze, importi e requisiti nella fonte collegata prima di presentare una domanda o un'offerta.
- **Non è consulenza.** Né la chat né le schede costituiscono consulenza legale, fiscale o tecnica. Per un'analisi del suo caso concreto, parli con un consulente di Ullswater.
- **Nessuna decisione automatizzata su di lei.** L'IA non decide se lei può acquistare, quale prezzo paga né se ottiene un finanziamento.
- **I suoi dati non addestrano modelli.** Ciò che scrive nella chat viene inviato al modello solo per risponderle; i fornitori non lo usano per addestrare i propri modelli. Non scriva dati personali di terzi né informazioni riservate.

## 3. Come controlliamo la qualità

- Le schede sono generate solo a partire dai documenti ufficiali pubblicati e citano sempre la fonte e la data.
- Verifichiamo a campione le schede generate e correggiamo gli errori individuati.
- Se trova un errore, ci scriva a eufunding@ullswaterinvestments.com. Se aveva un account e ha usato un credito, glielo restituiamo quando accogliamo il reclamo (Condizioni generali di contratto, clausola 8).
- Il personale di Ullswater che verifica schede e report ha ricevuto formazione sull'uso dell'IA (art. 4 AI Act).

## 4. Classificazione secondo l'AI Act

Nessuno dei nostri usi rientra nell'elenco dei sistemi ad alto rischio dell'allegato III del Regolamento: la chat informa su bandi pubblici e le schede sintetizzano documenti pubblici. Ci si applicano gli obblighi di trasparenza dell'articolo 50 e di alfabetizzazione dell'articolo 4, che rispettiamo come qui descritto. [REVISAR: confermare la classificazione e il ruolo di Ullswater (fornitore del sistema di chat e di schede che integra modelli di terzi, e deployer).]

---

## Allegato. Testi brevi per l'interfaccia

Per il team tecnico (capitoli 6 e 10).

**All'apertura della chat (fisso, sopra la casella di testo):**
> Assistente di IA. Le risposte sono generate automaticamente e possono contenere errori; verifichi sempre il documento ufficiale. Non scriva dati personali né riservati. [Maggiori informazioni](/aviso-ia/)

**In ogni scheda (web, sotto il titolo):**
> Elaborata con IA a partire dai documenti ufficiali · [data] · Revisione a campione · Prevale il documento ufficiale

**Piè di pagina di ogni pagina del PDF:**
> Scheda elaborata con intelligenza artificiale da Ullswater Investments a partire da [fonte], dati al [data]. Informativa; non costituisce consulenza. Prevale il documento ufficiale: [link].

**Metadati del PDF** (marcatura leggibile da macchina, art. 50.2): campo `Producer`/`Creator` con «Ullswater · generato con IA» e una proprietà XMP `ullswater:ai-generated = true` con il modello e la data. [REVISAR técnico: verificare se lo standard di marcatura del codice di buone pratiche della Commissione richiede un altro formato.]

**Report Enterprise (copertina):**
> Report elaborato con l'aiuto dell'intelligenza artificiale e rivisto da [nome], consulente di Ullswater Investments.

**Nella casella di accettazione del pagamento:**
> Ho letto e accetto le Condizioni generali di contratto (versione 2026-12) e dichiaro di contrattare per conto di un'impresa o come professionista. So che le schede sono elaborate con IA e che prevale sempre il documento ufficiale.

> **Nota IT (no publicar):** para clientes italianos, esta casilla no basta para las cláusulas «vessatorie». Añadir el paso de aprobación específica con OTP propuesto al final de la cláusula 15 de las Condiciones.
