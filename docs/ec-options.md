# Telangana EC: where it can come from, and what TruDocs could offer

Checked on 30 Nov 2026 by opening each government page in a browser, as a visitor would. No login was used.

An Encumbrance Certificate (EC) lists every registered transaction on a property. It is the main document in any property check, so it is the most-asked-for tool TruDocs does not yet have in Telangana.

## Where a Telangana EC can come from

Telangana keeps property registrations in two places, so there are two kinds of EC:

- **Sub-Registrar offices (IGRS).** These hold urban property, and farm land registered before November 2020.
- **Tahsildars, acting as joint sub-registrars.** Since Dharani (November 2020), and now Bhu Bharati, farm land is registered by Tahsildars. These registrations are not in IGRS's EC, which is why Bhu Bharati's document search lists "Tahsildar & Jt. Registrar" offices.

| # | Source | What it gives | What it needs | Usable by TruDocs? |
|---|---|---|---|---|
| 1 | IGRS **Encumbrance Search (EC)** (`registration.telangana.gov.in/EncumbranceSearch.htm`) | The EC for documents registered at Sub-Registrar offices | A citizen account (mobile or email, password, captcha; sign-up with a mobile OTP) | Only with a TruEstate account (option A below) |
| 2 | IGRS **Certified Copy** / EC application | A certified EC or certified copy of a document | Login and a fee, or a form handed in at the office | No: paid and partly offline |
| 3 | Bhu Bharati **"Encumbrance Details"** card | Opens "eChallan / Application Status", an application tracker | Application type and number, captcha | No: the card is labelled EC but is not one |
| 4 | Bhu Bharati **"EC Details Before Dharani"** | Was farm land EC before 2020 | Not applicable | No: the page it opens (`prereg.telangana.gov.in/AgricultureEC`) answers 404 Not Found |
| 5 | Bhu Bharati **Registered Document Details** (`bhubharati.telangana.gov.in/RegDocumentDetails`) | The details of one registered farm-land document since 2020 | Document number, year, district, Tahsildar office, captcha. **No login.** | **Yes** (option D) |

How option 5 works, from the page's own JavaScript:
- The district choice loads the Tahsildar offices.
- The form posts `DocNo`, `ryear`, `SRO` and the captcha to `getDocDataInfo`.
- A reply of `1` means "Please enter valid Registered Document Details"; anything else is the result table.
- The year may not be in the future.

## What TruDocs could offer

**A. IGRS EC with a TruEstate account.**
- The full EC for most property, like the Karnataka EC tool.
- It needs a citizen account that TruEstate owns, and someone who holds its mobile number.
- The team already set this aside because one account serving every visitor goes against the portal's terms and can be blocked. That is a management decision, not a technical one.

**B. The visitor logs in to IGRS with their own account, through TruDocs.**
- Not recommended: TruDocs would be handling people's government passwords.

**C. Link out.**
- TruDocs explains how to get the EC on IGRS and sends the visitor there.
- Safe, but it adds little.

**D. Bhu Bharati registered documents (public).**
- A new tool: type a document number and get that document's registered details as a PDF.
- It covers farm land since 2020, the part IGRS's EC does not.
- No login is needed, so it stays within the rules.
- The visitor types the captcha themselves, as the TruDocs playbook prefers. Solving it automatically, as Land Details and RERA do, is a choice for the team.

## Recommendation

Build **D** first, as a public tool within the rules. Decide **A** as a team, because it is the real EC.

## Questions for the team

1. Can TruEstate hold an IGRS citizen account for TruDocs? Whose mobile and email would it use, and is the team comfortable with the portal's terms?
2. For new tools, should the visitor type the captcha (the playbook's way) or should the server solve it (how Land Details and RERA work today)?
3. Is D useful enough to ship as its own tool ("Registered Document, Bhu Bharati")?
