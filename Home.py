from datetime import date

import streamlit as st
from PIL import Image

from db import inicializar_esquema
from ocr import (
    detectar_fecha,
    detectar_items,
    extraer_texto,
    extraer_texto_pdf,
    renderizar_primera_pagina_pdf,
)

st.set_page_config(page_title="Identificador de Ticket", page_icon=":material/receipt_long:")

inicializar_esquema()

st.title("Identificador de Ticket")
st.write("Sube o toma una foto de tu ticket (o sube un PDF) para extraer la fecha y los elementos comprados.")

origen_imagen = st.radio("¿Cómo quieres ingresar el ticket?", ["Tomar foto", "Subir archivo"], horizontal=True)

if origen_imagen == "Tomar foto":
    archivo_subido = st.camera_input("Toma una foto del ticket")
else:
    archivo_subido = st.file_uploader("Sube una imagen o un PDF del ticket", type=["png", "jpg", "jpeg", "pdf"])

if archivo_subido is not None:
    es_pdf = archivo_subido.type == "application/pdf" or archivo_subido.name.lower().endswith(".pdf")

    with st.spinner("Leyendo el ticket..."):
        if es_pdf:
            pdf_bytes = archivo_subido.getvalue()
            texto = extraer_texto_pdf(pdf_bytes)
            imagen_previa = renderizar_primera_pagina_pdf(pdf_bytes)
        else:
            imagen_previa = Image.open(archivo_subido)
            texto = extraer_texto(imagen_previa)
        fecha_detectada = detectar_fecha(texto)
        items_detectados = detectar_items(texto)

    st.image(imagen_previa, caption="Ticket cargado", width="stretch")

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
