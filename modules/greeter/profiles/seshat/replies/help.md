Seshat — finance + tax compliance.

**Receipts**
- Drop PDF/JPG/PNG in `data/inbox/`
- `inbox scan` — OCR + Qwen 14B parse (Farsi OK on extracted text)
- `inbox parse` — parse OCR-only items from cron
- `inbox status` · `receipt r_…`

**Tax**
- `deadlines` — upcoming from `config/tax-deadlines.yaml`

**Kanban** (pipeline): `kanban list` · `kanban done t_…` — no manual create

Writes to accountant/NAV → Approvals tab first.
