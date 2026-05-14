-- Le'Doc — run in Supabase SQL Editor
-- After: create private bucket "documents" in Storage UI

create extension if not exists "pgcrypto";

create table if not exists public.users (
  id uuid primary key default gen_random_uuid(),
  clerk_user_id text unique not null,
  email text,
  created_at timestamptz default now()
);

create table if not exists public.documents (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  filename text not null,
  file_path text not null,
  document_type text,
  status text default 'pending',
  created_at timestamptz default now()
);

create index if not exists idx_documents_user on public.documents(user_id);

create table if not exists public.reports (
  id uuid primary key default gen_random_uuid(),
  document_id uuid not null references public.documents(id) on delete cascade,
  report_json jsonb not null,
  risk_score integer,
  created_at timestamptz default now()
);

create index if not exists idx_reports_document on public.reports(document_id);

create table if not exists public.chat_sessions (
  id uuid primary key default gen_random_uuid(),
  document_id uuid not null references public.documents(id) on delete cascade,
  user_id uuid not null references public.users(id) on delete cascade,
  messages jsonb default '[]'::jsonb,
  created_at timestamptz default now()
);

create index if not exists idx_chat_document on public.chat_sessions(document_id);

alter table public.users enable row level security;
alter table public.documents enable row level security;
alter table public.reports enable row level security;
alter table public.chat_sessions enable row level security;

-- RLS blocks direct table access via the Supabase anon key.
-- Backend uses SUPABASE_SERVICE_KEY (service role bypasses RLS). Clerk auth only on FastAPI.

comment on table public.users is 'LeDoc users; backend uses service role for writes';
comment on table public.documents is 'Uploaded document metadata; file lives in Storage';
comment on table public.reports is 'Full LeDocReport JSON';
comment on table public.chat_sessions is 'Assist bot conversation per document';
