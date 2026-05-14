# Le'Doc

AI Document Intelligence + Decision Support platform: upload documents, get summaries, risk analysis, clauses, recommendations, and (Phase 2) document-grounded Q&A.

See `backend/.env.example` and `frontend/.env.example` for configuration.

### Stack

- **Frontend**: Next.js 14 App Router, Tailwind, Clerk, Vercel
- **Backend**: FastAPI on Render (see `render.yaml`)
- **Data**: Supabase PostgreSQL + Storage; optional Qdrant for vectors (prod); Chroma local (dev)

### Local development

```bash
# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # fill in keys
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

```bash
# Frontend
cd frontend
npm install
copy .env.example .env.local
npm run dev
```

Set `NEXT_PUBLIC_API_URL=http://localhost:8000` during local API development.

### Supabase

1. Run `supabase/schema.sql` in the Supabase SQL Editor.
2. Create a private bucket named `documents`.

### Pre-deployment checklist

- [ ] **Clerk:** replace `pk_test_` with `pk_live_` in Vercel environment variables
- [ ] **Clerk:** replace `sk_test_` with `sk_live_` in Render environment variables  
- [ ] **Clerk:** set production domain in Clerk dashboard → Domains
- [ ] **CORS_ORIGINS:** update to production Vercel URL in backend env vars
- [ ] **Supabase:** confirm RLS policies are active on all tables

### Deploy

- **Render** (API): connect the repo, set **Root Directory** to `backend`, or use the supplied `render.yaml`. Add all secret environment variables from `backend/.env.example`.
- **Vercel** (web): import the repo and set **Root Directory** to `frontend`. Copy `frontend/.env.example` into Project Settings and point `NEXT_PUBLIC_API_URL` at the Render API URL.

### Notes

- OCR for scanned PDFs requires [Tesseract](https://github.com/tesseract-ocr/tesseract) installed on the machine running the API. Render free dynos do not include Tesseract binaries by default; rely on text-layer PDFs/DOCX unless you add a custom build image.
- `DELETE /account/me` removes storage objects, vectors for your documents, then the user row (reports cascade).
"# LEDOC" 
