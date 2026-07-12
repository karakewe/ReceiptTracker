create table if not exists gastos (
    id bigserial primary key,
    fecha date not null,
    descripcion text not null,
    monto numeric(12,2) not null,
    comercio text,
    categoria text,
    origen text not null default 'manual',
    created_at timestamptz not null default now()
);
