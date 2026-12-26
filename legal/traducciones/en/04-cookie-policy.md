> **DRAFT v0.1 · English translation of the Spanish master of 5 December 2026 · DO NOT PUBLISH.**
> Translation prepared with AI assistance on 6 December 2026, pending human and legal review. The Spanish master (`legal/borradores/04-cookies.md`) prevails. Inventory taken from the ullswater-www and ullswater-calls code on 5 Dec 2026. Before publishing, check in the browser (Application tab) that there are no other cookies, including in the customer area and at checkout.

# Cookie Policy

**Version:** 2026-12 (draft)

## 1. What we use

Ullswater's websites **do not use advertising, analytics or tracking cookies**, either our own or third-party ones. We only use **technical or preference** cookies and local storage, which are needed for the website to work or to remember an option you have chosen. Under article 22.2 of the Spanish LSSI and the Spanish Data Protection Agency's Guide on the use of cookies, these cookies are exempt from consent, so **we do not show a cookie banner**. [REVISAR: see the note on `ucc`.]

Fonts are served from our own domain: Google Fonts and other external font services are not loaded.

## 2. List

| Name | Type | Set by | Purpose | Duration |
|---|---|---|---|---|
| `ulang` | Preference cookie | Ullswater (domain .ullswaterinvestments.com) | Remembering the language you chose (ES, EN, IT or PT) across all our websites | 1 year |
| `ucc` | Technical cookie | Ullswater (domain .ullswaterinvestments.com) | Storing the country you are visiting from (obtained from Cloudflare) to show the website in your language without looking it up on every page. It does not store the IP address | 7 days |
| `uaa-s`, `uaa-h`, `uaa-g`, `aeu-h` | Browser session storage | Ullswater | Keeping the AI assistant conversation while the tab is open | Deleted when the tab is closed |
| `uaa-x` | Browser local storage | Ullswater | Carrying the AI assistant conversation over to the next page when you leave the current one (the last 12 questions and answers and a random conversation code) | Deleted when read on the next page; ignored after 2 minutes |
| [PENDIENTE] customer area session cookie | Technical cookie | Ullswater | Keeping you signed in to your account | [PENDIENTE: e.g. 30 days] |
| `__cf_bm` and similar | Technical cookie | Cloudflare (our network and security provider) | Distinguishing people from bots and protecting the website against attacks | 30 minutes |
| Stripe cookies (`__stripe_mid`, `__stripe_sid`, etc.) | Technical payment security cookies | Stripe, only on Stripe's checkout page (checkout.stripe.com) | Preventing payment fraud | According to Stripe's policy |

[REVISAR técnico: confirm whether Cloudflare sets `__cf_bm` or `cf_clearance` on our domains (depends on the Bot Management or Turnstile challenge configuration). If checkout uses hosted Stripe Checkout, Stripe only sets cookies on its own domain, not ours.]

**Note for the lawyer on `ucc`.** It is set without any action by the user, from the country returned by Cloudflare, to choose the language. We consider it technical (personalising the language by location, which the AEPD Guide treats as exempt when it serves to provide the service requested). If the lawyer disagrees, the alternative is not to store it and to look up the country on each visit.

## 3. How to delete or block them

You can delete or block cookies in your browser settings. If you block technical cookies, the website may not remember your language or your session.

## 4. Changes

If in future we add cookies that require consent (for example, analytics), we will ask for it before using them through a banner and will update this policy.
