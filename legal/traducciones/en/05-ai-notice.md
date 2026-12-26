> **DRAFT v0.1 · English translation of the Spanish master of 5 December 2026 · DO NOT PUBLISH.**
> Translation prepared with AI assistance on 6 December 2026, pending human and legal review. The Spanish master (`legal/borradores/05-aviso-ia.md`) prevails. It meets the transparency obligations of article 50 of Regulation (EU) 2024/1689 on artificial intelligence (AI Act), applicable from 2 August 2026. The short texts that must appear in the chat and in the briefs are at the end.

# Artificial Intelligence Notice

**Version:** 2026-12 (draft)

## 1. Where we use AI

| Service | What the AI does | Human review |
|---|---|---|
| **Chat assistant** | Answers questions about funding calls and tenders using our database and the official documents | No. Answers are automatic |
| **Briefs on calls and tenders** (web and PDF) | Summarises and organises the official documents: requirements, deadlines, amounts, criteria and professional section | On a sample basis: one in five briefs among the first 200 for each country; after that, one in twenty |
| **Translations and summaries** on the websites | Translates texts into Spanish, Italian and Portuguese and summarises calls | On a sample basis |
| **Enterprise reports** | Helps the consultant prepare the report | Yes. Every report is reviewed and signed by an Ullswater consultant |

We use third-party general-purpose models, mainly **Claude, by Anthropic**, and, as a fallback, open-source models run on Cloudflare Workers AI. [REVISAR: keep this list the same as the provider list in the privacy policy. If public briefs are still generated with DeepSeek through Fluence, name it here too.]

> **Nota de revisión (no publicar):** a 6 dic 2026 las fichas sí se generan también con DeepSeek vía Fluence (y con la API global de Claude), así que habría que nombrarlo.

## 2. What you should know

- **You are talking to an AI.** The chat assistant is an artificial intelligence system, not a person. We tell you so when you open it.
- **The content is AI-generated.** Briefs and summaries carry the label "Produced with AI" with the date. The PDFs also state this in their metadata.
- **It may contain errors.** AI can make mistakes or leave information out, even when working from the official documents. **The official document always prevails.** Check deadlines, amounts and requirements in the linked source before submitting an application or a bid.
- **It is not advice.** Neither the chat nor the briefs are legal, tax or technical advice. For an analysis of your specific case, talk to an Ullswater consultant.
- **No automated decisions about you.** The AI does not decide whether you can purchase, what price you pay or whether you obtain a grant.
- **Your data does not train models.** What you type in the chat is sent to the model only to answer you; providers do not use it to train their models. Do not enter third parties' personal data or confidential information.

## 3. How we control quality

- Briefs are generated only from the published official documents and always cite the source and date.
- We review generated briefs on a sample basis and correct the errors found.
- If you find an error, write to us at eufunding@ullswaterinvestments.com. If you had an account and used a credit, we return it when we accept the claim (General Terms and Conditions, clause 8).
- Ullswater staff who review briefs and reports have received training in the use of AI (art. 4 AI Act).

## 4. Classification under the AI Act

None of our uses is on the list of high-risk systems in Annex III of the Regulation: the chat provides information on public calls and the briefs summarise public documents. We are subject to the transparency obligations of article 50 and the AI literacy obligations of article 4, which we meet as described here. [REVISAR: confirm the classification and Ullswater's role (provider of the chat and brief systems that integrate third-party models, and deployer).]

---

## Annex. Short texts for the interface

For the technical team (chapters 6 and 10).

**When opening the chat (fixed, above the text box):**
> AI assistant. Answers are generated automatically and may contain errors; always check the official document. Do not enter personal or confidential data. [More information](/aviso-ia/)

**On each brief (web, under the title):**
> Produced with AI from the official documents · [date] · Sample-based review · The official document prevails

**Footer of each PDF page:**
> Brief produced with artificial intelligence by Ullswater Investments from [source], data as of [date]. For information only; not advice. The official document prevails: [link].

**PDF metadata** (machine-readable marking, art. 50.2): `Producer`/`Creator` field with "Ullswater · generated with AI" and an XMP property `ullswater:ai-generated = true` with the model and date. [REVISAR técnico: check whether the marking standard in the Commission's code of practice requires another format.]

**Enterprise reports (cover):**
> Report prepared with the help of artificial intelligence and reviewed by [name], consultant at Ullswater Investments.

**In the acceptance checkbox at checkout:**
> I have read and accept the General Terms and Conditions (version 2026-12) and declare that I am contracting on behalf of a company or as a professional. I understand that the briefs are produced with AI and that the official document always prevails.
