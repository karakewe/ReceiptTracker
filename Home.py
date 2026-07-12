from datetime import date

import streamlit as st
from PIL import Image

from db import inicializar_esquema
from ocr import detectar_fecha, detectar_items, extraer_texto

st.set_page_config(page_title="Identificador de Ticket", page_icon=":material/receipt_long:")

inicializar_esquema()

st.title("Identificador de Ticket")
st.write("Sube o toma una foto de tu ticket para extraer la fecha y los elementos comprados.")

origen_imagen = st.radio("¿Cómo quieres ingresar el ticket?", ["Tomar foto", "Subir imagen"], horizontal=True)

if origen_imagen == "Tomar foto":
    imagen_archivo = st.camera_input("Toma una foto del ticket")
else:
    imagen_archivo = st.file_uploader("Sube una imagen del ticket", type=["png", "jpg", "jpeg"])

if imagen_archivo is not None:
    imagen = Image.open(imagen_archivo)
    st.image(imagen, caption="Ticket cargado", use_container_width=True)

    with st.spinner("Leyendo el ticket..."):
        texto = extraer_texto(imagen)
        fecha_detectada = detectar_fecha(texto)
        items_detectados = detectar_items(texto)

    st.subheader("Fecha del ticket")
    if fecha_detectada:
        st.success(f"Fecha detectada automáticamente: {fecha_detectada.strftime('%d/%m/%Y')}")
    else:
        st.warning("No se pudo detectar la fecha automáticamente. Ingrésala manualmente abajo.")
    fecha_final = st.date_input("Confirma o corrige la fecha", value=fecha_detectada or date.today())

    st.subheader("Elementos detectados")
    if items_detectados:
        st.info(f"Se detectaron {len(items_detectados)} elementos. Podrás revisarlos y corregirlos en la siguiente página.")
    else:
        st.warning("No se detectaron elementos automáticamente. Podrás agregarlos manualmente en la siguiente página.")

    comercio = st.text_input("Nombre del comercio (opcional)")

    with st.expander("Ver texto extraído por el OCR (para depuración)"):
        st.text(texto or "(sin texto detectado)")

    if st.button("Continuar a registrar gasto", type="primary"):
        st.session_state["ticket_fecha"] = fecha_final
        st.session_state["ticket_comercio"] = comercio
        st.session_state["ticket_items"] = items_detectados
        st.switch_page("pages/1_Registrar_Gasto.py")
else:
    st.info("También puedes ir directo a la página **Registrar Gasto** (menú lateral) para añadir un gasto manual sin ticket.")
