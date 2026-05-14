import os
from fastapi import FastAPI, UploadFile, File
import uvicorn
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from PIL import Image
import io

# Inicializamos la API
app = FastAPI(title="API de Triaje Médico - Detección de Neumonía")

# --- SOLUCIÓN SENIOR: Rutas dinámicas ---
# 1. Calculamos la ruta absoluta de la carpeta donde está este archivo (app/)
DIRECTORIO_APP = os.path.dirname(os.path.abspath(__file__))
# 2. Subimos un nivel (al directorio raíz) y entramos a la carpeta 'models'
MODEL_PATH = os.path.join(DIRECTORIO_APP, "..", "models", "triage_cnn_v1.keras")

try:
    model = load_model(MODEL_PATH)
    print(f"✅ Modelo cargado correctamente desde: {MODEL_PATH}")
except Exception as e:
    print(f"❌ Error al cargar el modelo. Verifica la ruta: {e}")

# Definimos el tamaño exacto con el que entrenamos la red
IMG_SIZE = 150

# --- Endpoint Raíz para evitar errores 404 en el navegador ---
@app.get("/")
def home():
    return {"mensaje": "API de Triaje Médico Operativa. Usa el frontend de Streamlit para interactuar."}

@app.post("/predict")
async def predict_pneumonia(file: UploadFile = File(...)):
    # 1. Leer la imagen subida
    contents = await file.read()
    img = Image.open(io.BytesIO(contents)).convert('L') # 'L' es para escala de grises
    
    # 2. Preprocesamiento idéntico al del entrenamiento
    img = img.resize((IMG_SIZE, IMG_SIZE))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0) # Añadimos la dimensión del batch
    img_array = img_array / 255.0 # Normalización
    
    # 3. Predicción
    prediccion_prob = model.predict(img_array)[0][0]
    
    # 4. Lógica de negocio: Threshold de 0.5
    if prediccion_prob > 0.5:
        clase = "Neumonía"
        confianza = float(prediccion_prob)
    else:
        clase = "Normal"
        confianza = float(1.0 - prediccion_prob)
        
    return {
        "diagnostico": clase,
        "probabilidad": f"{confianza * 100:.2f}%"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)