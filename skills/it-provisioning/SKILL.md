---
name: it-provisioning
description: Wavestone IT provisioning rules for new hires - role to laptop, accounts and licences matrix, delivery lead times, and the policy on privileged or sensitive access. Use whenever deciding what IT kit a new hire gets, whether it will arrive before the start date, or whether an access request is allowed. Trigger on laptop, accounts, licences, access rights, VPN, admin role or provisioning questions.
---

# IT provisioning rules

Source of truth for quantities and lead times is `it-catalog.md` (provided with the task). Apply the rules below to it.

## 1. Role → kit matrix
| Role family | Laptop | Accounts | Licences |
|---|---|---|---|
| Consultant / Senior Consultant (default) | Standard laptop | AD, mail, Teams, intranet, timesheet, VPN, FIDO2 token | M365 E3, Acrobat |
| CIR / forensics team | Standard laptop, or performance laptop if justified by disk imaging | as above | + Forensic suite (manager approval) |
| Manager and above | Standard laptop + smartphone | as above | as above |

## 2. Lead time rule
- Compute: order date (today if not yet ordered) + lead time in **business days** vs the start date.
- If delivery is after the start date → flag **LAPTOP LATE** and propose a fallback: loaner standard laptop (in stock, 2 days) for day 1, and/or order the standard model instead.
- Never report a laptop as "ready for day 1" without that calculation.

## 3. Sensitive / privileged access
- Admin access to client data vaults is reserved for Manager level and above.
- A Senior Consultant can get it only by **exception**: CISO written approval + clean criminal-record extract + signed confidentiality agreement; 5 business days after complete file.
- If any of those is missing: classify as **NON-STANDARD, NOT GRANTABLE ON DAY 1**; propose the read-only analyst role as interim and name the approver (CISO).
- Check whether the staffing date of the engagement requiring the access is earlier than the earliest possible grant date, and say so.

## 4. Output format (max ~300 words)
1. LAPTOP: model, justification, order date, delivery date vs start date, fallback
2. ACCOUNTS & LICENCES: table item | standard/non-standard | approval | ETA
3. NON-STANDARD ACCESS: request, policy conflict, approver, interim solution
4. RISKS for day 1 with a fallback each
