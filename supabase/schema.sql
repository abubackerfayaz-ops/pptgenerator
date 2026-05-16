-- Supabase schema for Research PPT Platform (Release 4+)

create table if not exists projects (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade,
  title text not null,
  topic text not null,
  mode text not null default 'academic',
  theme text not null default 'modern',
  status text not null default 'pending',
  presentation_id text,
  created_at timestamptz default now()
);

create table if not exists pipeline_runs (
  id uuid primary key default gen_random_uuid(),
  project_id uuid references projects(id) on delete cascade,
  agent_step text,
  artifacts jsonb default '{}',
  created_at timestamptz default now()
);

create table if not exists presentations (
  id text primary key,
  project_id uuid references projects(id),
  slide_json jsonb,
  pptx_url text,
  pdf_url text,
  created_at timestamptz default now()
);

create table if not exists sources (
  id uuid primary key default gen_random_uuid(),
  presentation_id text references presentations(id),
  url text not null,
  title text,
  snippet text,
  cited_on_slide int
);

alter table projects enable row level security;
create policy "Users own projects" on projects for all using (auth.uid() = user_id);
