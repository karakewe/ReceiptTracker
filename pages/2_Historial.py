import streamlit as st

from db import eliminar_gasto, obtener_gastos

st.set_page_config(page_title="Historial de Gastos", page_icon=":material/bar_chart:")
st.title("Historial de Gastos")

df = obtener_gastos()

if df.empty:
    st.info("Todavía no hay gastos registrados.")
else:
    st.metric("Total gastado", f"${df['monto'].sum():,.2f}")
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.subheader("Eliminar un gasto")
    id_a_eliminar = st.selectbox("Selecciona el ID a eliminar", options=df["id"].tolist())
    if st.button("Eliminar", type="secondary"):
        eliminar_gasto(id_a_eliminar)
        st.success(f"Gasto {id_a_eliminar} eliminado.")
        st.rerun()
