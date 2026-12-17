create table if not exists public.portal_broadcasts (
    id text primary key,
    title text not null,
    name text not null,
    last_seen bigint not null
);
alter table public.portal_broadcasts enable row level security;
revoke all on public.portal_broadcasts from anon, authenticated;
grant select, insert, update on public.portal_broadcasts to service_role;
