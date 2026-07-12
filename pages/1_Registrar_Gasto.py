from datetime import date

import pandas as pd
import streamlit as st

from db import insertar_gasto, insertar_gastos_multiples

st.set_page_config(page_title="Registrar Gasto", page_icon=":material/payments:")
st.title("Registrar Gasto")

tiene_ticket = "ticket_items" in st.session_state

tab_ticket, tab_manual = st.tabs(["Desde ticket", "Gasto manual"])

with tab_ticket:
    if tiene_ticket:
        st.write(f"**Fecha:** {st.session_state['ticket_fecha'].strftime('%d/%m/%Y')}")
        st.write(f"**Comercio:** {st.session_state.get('ticket_comercio') or 'No especificado'}")

        items = st.session_state["ticket_items"]
        df = pd.DataFrame(items) if items else pd.DataFrame(columns=["descripcion", "monto"])
        df_editado = st.data_editor(
            df,
            num_rows="dynamic",
            column_config={
                "descripcion": "Descripción",
                "monto": st.column_config.NumberColumn("Monto", format="$%.2f"),
            },
            use_container_width=True,
            key="editor_ticket",
        )

        if st.button("Guardar gastos del ticket", type="primary"):
            items_validos = df_editado.dropna(subset=["descripcion", "monto"]).to_dict("records")
            if not items_validos:
                st.error("No hay elementos válidos para guardar.")
            else:
                insertar_gastos_multiples(
                    items_validos,
                    fecha=st.session_state["ticket_fecha"],
                    comercio=st.session_state.get("ticket_comercio"),
                    origen="ticket",
                )
                st.success(f"Se guardaron {len(items_validos)} gastos correctamente.")
                del st.session_state["ticket_items"]
                del st.session_state["ticket_fecha"]
                del st.session_state["ticket_comercio"]
    else:
        st.info("Aún no has procesado ningún ticket. Ve a la página **Identificador de Ticket** para subir o tomar una foto.")

with tab_manual:
    st.write("Agrega un gasto manualmente, sin necesidad de una imagen.")
    with st.form("form_manual", clear_on_submit=True):
        fecha_manual = st.date_input("Fecha", value=date.today())
        descripcion_manual = st.text_input("Descripción del gasto")
        monto_manual = st.number_input("Monto", min_value=0.0, step=0.01, format="%.2f")
        comercio_manual = st.text_input("Comercio (opcional)")
        categoria_manual = st.text_input("Categoría (opcional)")
        enviado = st.form_submit_button("Guardar gasto", type="primary")

        if enviado:
            if not descripcion_manual or monto_manual <= 0:
                st.error("Ingresa una descripción y un monto válido.")
            else:
                insertar_gasto(
                    fecha=fecha_manual,
                    descripcion=descripcion_manual,
                    monto=monto_manual,
                    comercio=comercio_manual or None,
                    categoria=categoria_manual or None,
                    origen="manual",
                )
                st.success("Gasto guardado correctamente.")
