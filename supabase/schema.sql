-- MHT CET mock test: storage for synced attempts. Paste into Supabase > SQL Editor > Run.
-- Every table is locked to the signed-in user with Row Level Security.

create table if not exists public.attempts (          -- one row per submitted test, kept forever
  id         uuid primary key default gen_random_uuid(),
  user_id    uuid not null default auth.uid() references auth.users(id) on delete cascade,
  client_id  bigint not null,                          -- the test's local id, so re-syncs never duplicate
  taken_at   timestamptz not null default now(),
  data       jsonb not null,                           -- settings, score, and every question: key, answer, time, mark, guess
  unique (user_id, client_id)
);
create table if not exists public.flags (              -- questions flagged as having a doubtful key
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  qkey    text not null,
  primary key (user_id, qkey)
);
create table if not exists public.settings (           -- last-used test settings, synced across devices
  user_id uuid primary key default auth.uid() references auth.users(id) on delete cascade,
  cfg     jsonb not null,
  updated_at timestamptz not null default now()
);
create table if not exists public.keepalive (          -- harmless public row read by the weekly keep-alive ping
  id int primary key, note text
);
insert into public.keepalive values (1,'ping') on conflict do nothing;

alter table public.attempts  enable row level security;
alter table public.flags     enable row level security;
alter table public.settings  enable row level security;
alter table public.keepalive enable row level security;

create policy "own attempts" on public.attempts for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "own flags"    on public.flags    for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "own settings" on public.settings for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "ping read"    on public.keepalive for select to anon, authenticated using (true);

revoke all on public.attempts, public.flags, public.settings from anon;
grant select, insert, update, delete on public.attempts, public.flags, public.settings to authenticated;
grant select on public.keepalive to anon, authenticated;
