import streamlit as st
from sqlalchemy import text


def get_connection():
    return st.connection("gastos_db", type="sql")


def inicializar_esquema():
    conn = get_connection()
    with conn.session as s:
        s.execute(text("""
            create table if not exists gastos (
                id bigserial primary key,
                fecha date not null,
                descripcion text not null,
                monto numeric(12,2) not null,
                comercio text,
                categoria text,
                origen text not null default 'manual',
                created_at timestamptz not null default now()
            )
        """))
        s.commit()


def insertar_gasto(fecha, descripcion, monto, comercio=None, categoria=None, origen="manual"):
    conn = get_connection()
    with conn.session as s:
        s.execute(
            text("""
                insert into gastos (fecha, descripcion, monto, comercio, categoria, origen)
                values (:fecha, :descripcion, :monto, :comercio, :categoria, :origen)
            """),
            {
                "fecha": fecha,
                "descripcion": descripcion,
                "monto": monto,
                "comercio": comercio,
                "categoria": categoria,
                "origen": origen,
            },
        )
        s.commit()


def insertar_gastos_multiples(items, fecha, comercio=None, origen="ticket"):
    conn = get_connection()
    with conn.session as s:
        for item in items:
            s.execute(
                text("""
                    insert into gastos (fecha, descripcion, monto, comercio, categoria, origen)
                    values (:fecha, :descripcion, :monto, :comercio, :categoria, :origen)
                """),
                {
                    "fecha": fecha,
                    "descripcion": item["descripcion"],
                    "monto": item["monto"],
                    "comercio": comercio,
                    "categoria": item.get("categoria"),
                    "origen": origen,
                },
            )
        s.commit()


def obtener_gastos():
    conn = get_connection()
    return conn.query("select * from gastos order by fecha desc, id desc", ttl=0)


def eliminar_gasto(gasto_id):
    conn = get_connection()
    with conn.session as s:
        s.execute(text("delete from gastos where id = :id"), {"id": gasto_id})
        s.commit()
