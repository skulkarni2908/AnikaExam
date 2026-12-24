-- Gemini key checks. Paste into Supabase > SQL Editor > Run (once).
create table if not exists public.key_checks (
  id          bigint generated always as identity primary key,
  user_id     uuid not null default auth.uid() references auth.users(id) on delete cascade,
  qkey        text not null,              -- question id, e.g. img/physics__waves_266.jpg
  key_ans     text not null,              -- the answer key at the time of the check
  gemini_ans  text,                       -- Gemini's own answer (A-D), solved without seeing the key
  agrees      boolean,
  explanation text,
  model       text,
  reviewed    text,                       -- filled later when Claude reviews it: confirmed / key fixed / note added
  created_at  timestamptz not null default now()
);
create index if not exists key_checks_user_q on public.key_checks(user_id, qkey);
alter table public.key_checks enable row level security;
create policy "own checks" on public.key_checks for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
revoke all on public.key_checks from anon;
grant select, insert, update, delete on public.key_checks to authenticated;
