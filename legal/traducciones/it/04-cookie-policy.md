> **BOZZA v0.1 · Traduzione italiana dell'originale spagnolo del 5 dicembre 2026 · NON PUBBLICARE.**
> Traduzione preparata con l'aiuto dell'IA il 6 dicembre 2026, in attesa di revisione umana e legale. Prevale l'originale spagnolo (`legal/borradores/04-cookies.md`). Inventario ricavato dal codice di ullswater-www e ullswater-calls il 5 dic 2026. Prima di pubblicare, verificare nel browser (scheda Applicazione) che non vi siano altri cookie, anche nell'area clienti e nel pagamento.

> **Nota IT (no publicar):** la referencia italiana son las «Linee guida cookie e altri strumenti di tracciamento» del Garante (10 de junio de 2021) y el art. 122 del Codice privacy. Las cookies técnicas y de preferencia de idioma están exentas de consentimiento, y el Garante exige, como aquí, que la política explique cuáles son. Sobre `ucc`: el Garante trata como técnicas las cookies de funcionalidad que permiten navegar según criterios como el idioma; el riesgo es bajo, pero que lo confirme el abogado. No hace falta banner si solo hay cookies técnicas.

# Cookie policy

**Versione:** 2026-12 (bozza)

## 1. Che cosa usiamo

I siti di Ullswater **non usano cookie pubblicitari, di analisi né di tracciamento**, né propri né di terze parti. Usiamo solo cookie e archiviazione locale **tecnici o di preferenza**, necessari al funzionamento del sito o a ricordare un'opzione da lei scelta. Ai sensi dell'articolo 22.2 della LSSI spagnola e della Guida sull'uso dei cookie dell'AEPD, questi cookie sono esenti dal consenso, per cui **non mostriamo un banner dei cookie**. [REVISAR: vedere la nota su `ucc`.]

I caratteri tipografici sono serviti dal nostro dominio: non si carica Google Fonts né altri servizi esterni di caratteri.

## 2. Elenco

| Nome | Tipo | Chi lo imposta | A che cosa serve | Durata |
|---|---|---|---|---|
| `ulang` | Cookie di preferenza | Ullswater (dominio .ullswaterinvestments.com) | Ricordare la lingua che ha scelto (ES, EN, IT o PT) in tutti i nostri siti | 1 anno |
| `ucc` | Cookie tecnico | Ullswater (dominio .ullswaterinvestments.com) | Conservare il Paese da cui visita (ottenuto da Cloudflare) per mostrarle il sito nella sua lingua senza verificarlo a ogni pagina. Non conserva l'IP | 7 giorni |
| `uaa-s`, `uaa-h`, `uaa-g`, `aeu-h` | Archiviazione di sessione del browser | Ullswater | Mantenere la conversazione con l'assistente di IA finché la scheda è aperta | Si cancella alla chiusura della scheda |
| `uaa-x` | Archiviazione locale del browser | Ullswater | Portare la conversazione con l'assistente di IA alla pagina successiva quando lascia quella attuale (le ultime 12 domande e risposte e un codice casuale di conversazione) | Si cancella quando viene letta nella pagina successiva; viene ignorata dopo 2 minuti |
| [PENDIENTE] cookie di sessione dell'area clienti | Cookie tecnico | Ullswater | Mantenere l'accesso al suo account | [PENDIENTE: ad es. 30 giorni] |
| `__cf_bm` e simili | Cookie tecnico | Cloudflare (nostro fornitore di rete e sicurezza) | Distinguere le persone dai bot e proteggere il sito dagli attacchi | 30 minuti |
| Cookie di Stripe (`__stripe_mid`, `__stripe_sid`, ecc.) | Cookie tecnici di sicurezza del pagamento | Stripe, solo nella pagina di pagamento di Stripe (checkout.stripe.com) | Prevenire le frodi nei pagamenti | Secondo la politica di Stripe |

[REVISAR técnico: confermare se Cloudflare imposta `__cf_bm` o `cf_clearance` sui nostri domini (dipende dalla configurazione di Bot Management o della verifica Turnstile). Se il pagamento usa Stripe Checkout ospitato, Stripe imposta cookie solo sul proprio dominio, non sul nostro.]

**Nota per l'avvocato su `ucc`.** Viene impostato senza alcuna azione dell'utente, a partire dal Paese restituito da Cloudflare, per scegliere la lingua. Lo consideriamo tecnico (personalizzazione della lingua in base all'ubicazione, che la Guida dell'AEPD tratta come esente quando serve a prestare il servizio richiesto). Se l'avvocato non è d'accordo, l'alternativa è non conservarlo e verificare il Paese a ogni visita.

## 3. Come cancellarli o bloccarli

Può cancellare o bloccare i cookie dalle impostazioni del browser. Se blocca i cookie tecnici, il sito potrebbe non ricordare la sua lingua né la sua sessione.

## 4. Modifiche

Se in futuro aggiungeremo cookie che richiedono il consenso (ad esempio, di analisi), lo chiederemo prima di usarli tramite un banner e aggiorneremo la presente policy.
