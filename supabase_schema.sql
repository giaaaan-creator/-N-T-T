-- Chạy toàn bộ file này trong Supabase SQL Editor.
-- MVP dùng service_role key ở phía server Streamlit; tuyệt đối không đưa key này lên GitHub.

create extension if not exists pgcrypto;

create table if not exists public.events (
    id text primary key,
    name text not null,
    opens_at timestamptz not null,
    closes_at timestamptz not null,
    enabled boolean not null default true,
    created_at timestamptz not null default now(),
    constraint valid_event_window check (closes_at > opens_at)
);

create table if not exists public.trees (
    id uuid primary key default gen_random_uuid(),
    slug text unique not null,
    name text not null check (char_length(name) between 1 and 60),
    tree_type text not null check (tree_type in ('mai','dao')),
    event_id text not null references public.events(id),
    owner_token_hash text not null,
    is_active boolean not null default true,
    created_at timestamptz not null default now()
);

create table if not exists public.wishes (
    id uuid primary key default gen_random_uuid(),
    tree_id uuid not null references public.trees(id) on delete cascade,
    sender_name text not null default 'Một người bạn',
    message text not null check (char_length(message) between 1 and 500),
    is_anonymous boolean not null default false,
    ornament_type text not null default 'red_envelope'
      check (ornament_type in ('red_envelope','greeting_card','lantern','gold_coin','firework')),
    approved boolean not null default true,
    created_at timestamptz not null default now()
);

create index if not exists idx_trees_slug on public.trees(slug);
create index if not exists idx_trees_event on public.trees(event_id);
create index if not exists idx_wishes_tree_created on public.wishes(tree_id, created_at desc);
create index if not exists idx_wishes_approved on public.wishes(approved);

-- Dữ liệu mẫu: Tết Dương lịch 2027 và Tết Nguyên đán 2027.
-- Thời điểm mùng 1 Tết 2027 được đặt làm cấu hình ban đầu; có thể chỉnh ở Admin.
insert into public.events (id, name, opens_at, closes_at, enabled)
values
 ('solar_2027', 'Tết Dương lịch 2027', '2027-01-01 00:00:00+07', '2027-01-08 23:59:59+07', true),
 ('lunar_2027', 'Tết Nguyên đán 2027', '2027-02-06 00:00:00+07', '2027-02-13 23:59:59+07', true)
on conflict (id) do nothing;

-- Không cấp quyền truy cập trực tiếp cho anon/authenticated.
-- Ứng dụng Streamlit gọi Supabase bằng service_role key được lưu trong Secrets phía server.
alter table public.events enable row level security;
alter table public.trees enable row level security;
alter table public.wishes enable row level security;

revoke all on public.events from anon, authenticated;
revoke all on public.trees from anon, authenticated;
revoke all on public.wishes from anon, authenticated;
