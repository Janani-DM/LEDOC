# Supabase Storage — `documents` bucket

1. Create bucket **documents** (private).
2. Disable public access.
3. Upload via FastAPI using **service role** only; paths: `{clerk_user_id}/{document_id}/{filename}`.

Optional: add Storage policies if you use client-side upload with Supabase Auth later.
