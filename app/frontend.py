import streamlit as st
import requests
from PIL import Image
import io


# URL de nuestra API local
API_URL = "http://127.0.0.1:8000/predict"


st.set_page_config(
    page_title="Sistema de Triaje Medico con IA",
    page_icon="🩻",
    layout="wide",
)


st.markdown(
    """
    <style>
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1180px;
        }

        .hero {
            padding: 3rem 2.5rem;
            border-radius: 18px;
            background: linear-gradient(135deg, #0f172a 0%, #164e63 50%, #0f766e 100%);
            color: white;
            margin-bottom: 1.5rem;
            box-shadow: 0 24px 60px rgba(15, 23, 42, 0.18);
        }

        .hero h1 {
            font-size: 2.8rem;
            line-height: 1.05;
            margin-bottom: 1rem;
            letter-spacing: 0;
        }

        .hero p {
            font-size: 1.05rem;
            line-height: 1.7;
            color: rgba(255, 255, 255, 0.9);
            max-width: 850px;
        }

        .medical-card {
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            padding: 1.25rem;
            background: #ffffff;
            box-shadow: 0 12px 30px rgba(15, 23, 42, 0.06);
            margin-bottom: 1rem;
        }

        .scanner-header {
            padding: 1.35rem 1.5rem;
            border-radius: 14px;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            margin-bottom: 1.25rem;
        }

        .scanner-header h1 {
            font-size: 2rem;
            margin: 0;
            letter-spacing: 0;
        }

        .scanner-header p {
            margin: 0.45rem 0 0;
            color: #475569;
        }

        div.stButton > button {
            border-radius: 10px;
            border: 1px solid #0f766e;
            background: #0f766e;
            color: white;
            font-weight: 700;
            padding: 0.65rem 1.25rem;
        }

        div.stButton > button:hover {
            border-color: #115e59;
            background: #115e59;
            color: white;
        }

        [data-testid="stFileUploader"] {
            border: 1px dashed #94a3b8;
            border-radius: 12px;
            padding: 0.75rem;
            background: #f8fafc;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


if "pantalla_actual" not in st.session_state:
    st.session_state.pantalla_actual = "inicio"


def mostrar_inicio():
    st.markdown(
        """
        <section class="hero">
            <h1>Sistema de Triaje Médico con IA</h1>
            <p>
                Plataforma de apoyo clínico para el análisis preliminar de radiografías
                de tórax. El sistema utiliza una Red Neuronal Convolucional entrenada
                para identificar patrones compatibles con neumonía y ayudar a priorizar
                casos que podrían requerir revisión médica.
            </p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        """
        Esta aplicación analiza imágenes de radiografías de tórax en formato JPG o PNG
        y devuelve una clasificación orientativa entre **Normal** y **Neumonía**, junto
        con el porcentaje de confianza estimado por el modelo.

        Su propósito es servir como herramienta de apoyo al diagnóstico y al triaje
        médico. No sustituye la valoración de un profesional sanitario, la historia
        clínica del paciente ni otras pruebas complementarias.
        """
    )

    st.markdown("<br>", unsafe_allow_html=True)
    _, col_boton, _ = st.columns([1.2, 1, 1.2])
    with col_boton:
        if st.button("Escanear foto", use_container_width=True):
            st.session_state.pantalla_actual = "escaner"
            st.rerun()


def mostrar_escaner():
    if st.button("⬅ Volver al inicio"):
        st.session_state.pantalla_actual = "inicio"
        st.rerun()

    st.markdown(
        """
        <div class="scanner-header">
            <h1>Escáner de Radiografía Torácica</h1>
            <p>Carga una imagen médica y ejecuta el análisis mediante el modelo de IA.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_izquierda, col_derecha = st.columns([1.05, 0.95], gap="large")

    with col_izquierda:
        st.markdown("### Imagen del paciente")
        uploaded_file = st.file_uploader(
            "Selecciona una radiografía de tórax...",
            type=["jpg", "jpeg", "png"],
        )

        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Radiografía cargada", use_container_width=True)
        else:
            st.markdown(
                """
                <div class="medical-card">
                    <strong>Sin imagen cargada</strong><br>
                    Sube una radiografía de tórax para habilitar el análisis.
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_derecha:
        st.markdown("### Análisis y resultado")
        st.markdown(
            """
            <div class="medical-card">
                El análisis se enviará a la API local de FastAPI y devolverá el
                diagnóstico estimado por el modelo junto con su confianza.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if uploaded_file is None:
            st.button("Analizar Radiografía", use_container_width=True, disabled=True)
            st.info("Carga una radiografía para iniciar el análisis.")
        else:
            if st.button("Analizar Radiografía", use_container_width=True):
                with st.spinner("Analizando imagen mediante Red Neuronal Convolucional..."):
                    try:
                        # Enviamos la imagen a la API
                        bytes_data = uploaded_file.getvalue()
                        files = {"file": (uploaded_file.name, bytes_data, uploaded_file.type)}
                        response = requests.post(API_URL, files=files)
                        
                        if response.status_code == 200:
                            resultado = response.json()
                            diagnostico = resultado['diagnostico']
                            probabilidad = resultado['probabilidad']
                            
                            st.divider()
                            st.subheader("Resultado del Análisis:")
                            st.metric("Confianza de la IA", probabilidad)
                            
                            # Formato visual según el resultado
                            if diagnostico == "Neumonía":
                                st.error(f"🚨 **ALERTA DE TRIAJE: {diagnostico}** detectada.")
                                st.write(f"Nivel de confianza de la IA: **{probabilidad}**")
                                st.warning("Se recomienda revisión médica prioritaria.")
                            else:
                                st.success(f"✅ **DIAGNÓSTICO: {diagnostico}**")
                                st.write(f"Nivel de confianza de la IA: **{probabilidad}**")
                                st.info("No se detectan opacidades anómalas severas asociadas a neumonía.")
                        else:
                            st.error("Error al comunicarse con la API de predicción.")
                    
                    except requests.exceptions.ConnectionError:
                        st.error("🚨 No se pudo conectar con el servidor. ¿Te has asegurado de tener la API (FastAPI) encendida?")


if st.session_state.pantalla_actual == "inicio":
    mostrar_inicio()
elif st.session_state.pantalla_actual == "escaner":
    mostrar_escaner()
else:
    st.session_state.pantalla_actual = "inicio"
    st.rerun()
