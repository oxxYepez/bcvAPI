from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
from bs4 import BeautifulSoup
import urllib3


# Desactivamos la advertencia de seguridad (necesario para el BCV)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = FastAPI()

# Configuración de CORS para que Flutter Web pueda entrar
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permite a todos (después puedes poner solo tu dominio vercel)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"mensaje": "API BCV Activa. Ve a /bcv para ver la tasa."}

@app.get("/tasaDolar")
def get_tasa():
    url = "http://www.bcv.org.ve/"
    # Headers para fingir que somos un navegador Chrome real
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        # verify=False es el truco para que no falle el certificado del BCV
        response = requests.get(url, headers=headers, verify=False, timeout=25)
        
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="El sitio del BCV no respondió correctamente")

        soup = BeautifulSoup(response.content, "html.parser")
        
        # Selector actualizado para buscar el Dólar
        dolar_div = soup.select_one('#dolar .field-content .recuadrotsmc .centrado strong')
        
        if not dolar_div:
            raise HTTPException(status_code=500, detail="No se encontró el selector del dólar en el HTML")

        # Limpieza: "36,54" -> 36.54
        texto_tasa = dolar_div.text.strip().replace(',', '.')
        tasa = float(texto_tasa)

        # Intentamos sacar la fecha también
        fecha_span = soup.select_one('.date-display-single')
        fecha = fecha_span.text.strip() if fecha_span else "Fecha no encontrada"

        return {
            "moneda": "USD",
            "tasa": tasa,
            "fecha_bcv": fecha,
            "status": "success"
        }

    except Exception as e:
        return {
            "status": "error", 
            "mensaje": str(e),
            "recomendacion": "Usar valor de respaldo de Supabase"
        }

@app.get("/tasaEuro")
def get_tasa():
    url = "http://www.bcv.org.ve/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        # verify=False es el truco para que no falle el certificado del BCV
        response = requests.get(url, headers=headers, verify=False, timeout=25)
        
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="El sitio del BCV no respondió correctamente")

        soup = BeautifulSoup(response.content, "html.parser")
        
        # Selector actualizado para buscar el Dólar
        euro_div = soup.select_one('#euro .field-content .recuadrotsmc .centrado strong')
        
        if not euro_div:
            raise HTTPException(status_code=500, detail="No se encontró el selector del dólar en el HTML")

        texto_tasa = euro_div.text.strip().replace(',', '.')
        tasa = float(texto_tasa)

        # Intentamos sacar la fecha también
        fecha_span = soup.select_one('.date-display-single')
        fecha = fecha_span.text.strip() if fecha_span else "Fecha no encontrada"

        return {
            "moneda": "EUR",
            "tasa": tasa,
            "fecha_bcv": fecha,
            "status": "success"
        }

    except Exception as e:
        return {
            "status": "error", 
            "mensaje": str(e),
            "recomendacion": "Usar valor de respaldo de Supabase"
        }