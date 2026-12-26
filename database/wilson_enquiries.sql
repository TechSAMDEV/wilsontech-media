-- Wilson website enquiries table, for a new Supabase project (SQL editor > New query > Run).
-- The same table the preview site uses: visitors can add an enquiry but can never read, change or delete one.
-- Read enquiries in the Supabase dashboard (Table editor > wilson_enquiries) while signed in.

create table public.wilson_enquiries (
  id         bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  kind       text not null check (kind in ('quote', 'dealer', 'contact')),
  name       text not null check (char_length(name) between 2 and 120),
  company    text check (char_length(company) <= 160),
  phone      text check (char_length(phone) <= 40),
  email      text check (char_length(email) <= 200),
  state      text check (char_length(state) <= 60),
  interest   text check (char_length(interest) <= 120),
  message    text check (char_length(message) <= 4000),
  page       text check (char_length(page) <= 200),
  status     text not null default 'new' check (status in ('new', 'contacted', 'closed')),
  constraint wilson_enquiries_reachable check (coalesce(phone, '') <> '' or coalesce(email, '') <> '')
);

alter table public.wilson_enquiries enable row level security;

revoke all on public.wilson_enquiries from anon, authenticated;
grant insert (kind, name, company, phone, email, state, interest, message, page)
  on public.wilson_enquiries to anon;

create policy "wilson site visitors can submit enquiries"
  on public.wilson_enquiries for insert to anon
  with check (status = 'new');
