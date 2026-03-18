import streamlit as st
import pandas as pd
from skyfield.api import load, N, W, wgs84
import datetime
import calendar

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Analizador Astronómico", page_icon="🌌", layout="wide")

# --- ESTILOS CSS PERSONALIZADOS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Inter:wght@300;400;600;800&display=swap');

    :root {
        --primary-gold: #FFD700;
        --accent-purple: #9d50bb;
        --deep-black: #050505;
        --glass-bg: rgba(255, 255, 255, 0.05);
        --glass-border: rgba(255, 255, 255, 0.1);
    }

    [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle at top right, #1a1a2e, #050505);
        color: #e0e0e0;
        font-family: 'Inter', sans-serif;
    }

    /* Background image layer */
    .stApp {
        background-image: url('https://images.unsplash.com/photo-1506318137071-a8e063b4b477?q=80&w=2070&auto=format&fit=crop');
        background-attachment: fixed;
        background-size: cover;
    }

    /* Sidebar Glassmorphism & Text Visibility */
    [data-testid="stSidebar"] {
        background-color: rgba(10, 10, 20, 0.9) !important;
        backdrop-filter: blur(20px);
        border-right: 1px solid var(--glass-border);
    }
    
    [data-testid="stSidebar"] .stMarkdown, 
    [data-testid="stSidebar"] label, 
    [data-testid="stSidebar"] .stCaption {
        color: #ffffff !important;
        font-weight: 400 !important;
    }
    
    [data-testid="stSidebar"] .stCaption {
        opacity: 0.8;
    }

    h1, h2, h3 {
        font-family: 'Orbitron', sans-serif !important;
        background: linear-gradient(135deg, #FFF 0%, #FFD700 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700 !important;
    }

    .peak-card {
        background: rgba(26, 28, 35, 0.7);
        backdrop-filter: blur(15px);
        border-radius: 12px;
        padding: 20px;
        border: 1px solid var(--glass-border);
        border-left: 6px solid var(--primary-gold);
        box-shadow: 0 8px 25px rgba(0,0,0,0.5);
        margin-bottom: 20px;
        transition: transform 0.3s ease;
        max-width: 600px;
    }
    
    .peak-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(255, 215, 0, 0.1);
    }

    .peak-title {
        color: var(--primary-gold);
        font-family: 'Orbitron', sans-serif;
        font-size: 0.8rem;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 8px;
        opacity: 0.9;
    }

    .peak-value {
        font-size: 3rem;
        line-height: 1;
        font-weight: 800;
        color: white;
        margin-bottom: 8px;
        text-shadow: 0 0 15px rgba(255,215,0,0.2);
    }

    .peak-time {
        font-size: 1.4rem;
        color: #b0b5c1;
        font-weight: 300;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    /* Buttons Customization */
    .stButton > button {
        border-radius: 10px !important;
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 600 !important;
        transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
    }
    
    div[data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid var(--glass-border);
    }
</style>
""", unsafe_allow_html=True)

# --- CABECERA PRINCIPAL ---
st.title("🌟 Estrella de Belén")

# --- VALORES POR DEFECTO ---
if 'observers' not in st.session_state:
    st.session_state.observers = [
        {"nombre": "Observador 1", "lat": -27.3668, "lon": 70.3314}
    ]

@st.cache_resource(show_spinner="⏳ Cargando efemérides (de421.bsp)...")
def cargar_datos_astronomicos():
    ts = load.timescale()
    planets = load('de421.bsp')
    return ts, planets

ts, planets = cargar_datos_astronomicos()

import json
from urllib.request import Request, urlopen
from urllib.parse import quote

def buscar_coordenadas(ciudad):
    """Busca lat/lon usando Nominatim (OpenStreetMap)"""
    try:
        # Refinamos la búsqueda para priorizar asentamientos/ciudades y obtener detalles
        url = f"https://nominatim.openstreetmap.org/search?q={quote(ciudad)}&format=json&limit=1&addressdetails=1"
        req = Request(url, headers={'User-Agent': 'Belen-App-Stitch-v2'})
        with urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            if data:
                # Priorizar el nombre de la ciudad/pueblo sobre el display_name completo
                addr = data[0].get('address', {})
                city_name = addr.get('city') or addr.get('town') or addr.get('village') or addr.get('municipality') or data[0]['display_name'].split(',')[0]
                return float(data[0]['lat']), float(data[0]['lon']), city_name
    except Exception as e:
        st.error(f"Error al buscar: {e}")
    return None

# --- BARRA LATERAL (CONTROLES) ---
with st.sidebar:
    st.header("⚙️ Parámetros")
    
    fecha_seleccionada = st.date_input(
        "📅 Fecha a analizar", 
        datetime.date.today(),
        min_value=datetime.date(1800, 1, 1),
        max_value=datetime.date(2200, 12, 31)
    )
    
    iniciar_calculo = st.button("🚀 Iniciar Cálculo Diario", type="primary", use_container_width=True)
    iniciar_mes = st.button("📅 Escanear Mes Completo", type="secondary", use_container_width=True)
    
    st.divider()
    st.subheader("📍 Mis Observadores")
    
    # Trabajamos directamente con la lista en session_state
    for i in range(len(st.session_state.observers)):
        obs = st.session_state.observers[i]
        
        # El título del expander refleja el nombre actual
        with st.expander(f"👤 {obs['nombre']}", expanded=(i == len(st.session_state.observers)-1)):
            c1, c2 = st.columns([3, 1])
            q = c1.text_input("🔍 Ciudad", value="", placeholder="Ej: La Serena", key=f"q_{i}")
            if c2.button("Ir", key=f"go_{i}"):
                res = buscar_coordenadas(q)
                if res:
                    st.session_state.observers[i]['lat'] = res[0]
                    st.session_state.observers[i]['lon'] = res[1]
                    st.session_state.observers[i]['nombre'] = res[2]
                    # Actualizar las llaves de los widgets para forzar el refresco
                    st.session_state[f"lat_{i}"] = res[0]
                    st.session_state[f"lon_{i}"] = res[1]
                    st.rerun()
                else:
                    st.warning("No encontrado")

            # Las entradas manuales siguen existiendo para ajustes finos, 
            # pero el Nombre manual fue eliminado como pediste.
            st.session_state.observers[i]['lat'] = st.number_input("Latitud", value=obs['lat'], format="%.4f", key=f"lat_{i}")
            st.session_state.observers[i]['lon'] = st.number_input("Longitud", value=obs['lon'], format="%.4f", key=f"lon_{i}")
            
            if st.button(f"🗑️ Eliminar", key=f"del_{i}") and len(st.session_state.observers) > 1:
                st.session_state.observers.pop(i)
                st.rerun()
                
    if st.button("➕ Añadir Observador", use_container_width=True):
        st.session_state.observers.append({"nombre": f"Nuevo..", "lat": -27.0, "lon": 70.0})
        st.rerun()

# --- MOTOR DE CÁLCULO ---
def calcular_puntaje(mediciones):
    puntaje = 0
    # mediciones[0]=fecha, [1]=hora, luego AZ, ALT para 10 cuerpos (indices 2-21)
    # Bonos por Azimut (indices impares 3, 5... 21)
    for i_a in range(3, 22, 2):
        for i_b in range(i_a + 2, 22, 2):
            delta = abs(float(mediciones[i_a]) - float(mediciones[i_b]))
            if delta <= 2.5:
                bono = 0
                if delta < 2.5: bono = 40
                if delta < 2: bono = 60
                if delta < 1: bono = 120
                if delta < 0.5: bono = 240
                if delta < 0.25: bono = 480
                puntaje += bono
                
                # Bono Ocultación (Altura)
                delta2 = abs(float(mediciones[i_a - 1]) - float(mediciones[i_b - 1]))
                if delta < 3 and delta2 < 3:
                    p_extra = 0
                    if delta2 < 3: p_extra = 40 
                    if delta2 < 2: p_extra = 60  
                    if delta2 < 1: p_extra = 120 
                    if delta2 < 0.5: p_extra = 240
                    if delta2 < 0.25: p_extra = 480
                    puntaje += 3 * (p_extra * 6)

    # Bonos por Suma Azimut (indices impares)
    for i_a in range(3, 22, 2):
        for i_b in range(i_a + 2, 22, 2):
            delta = abs(float(mediciones[i_a]) + float(mediciones[i_b]))
            if delta <= 2:
                bono = 0
                if delta < 2: bono = 20
                if delta < 1: bono = 40
                if delta < 0.5: bono = 60
                if delta < 0.25: bono = 120
                puntaje += bono
    
    # Bonos por Altura (indices pares 2, 4... 20)
    for i_a in range(2, 21, 2):
        for i_b in range(i_a + 2, 21, 2):
            delta = abs(float(mediciones[i_a]) - float(mediciones[i_b]))
            if delta <= 1:
                bono = 0
                if delta < 2: bono = 40
                if delta < 1: bono = 80
                if delta < 0.5: bono = 120
                if delta < 0.25: bono = 240
                puntaje += bono

    # Bonos por Oposición (Altura)
    for i_a in range(2, 21, 2):
        for i_b in range(i_a + 2, 21, 2):
            delta = abs(float(mediciones[i_a]) - float(mediciones[i_b]))
            if 173 <= delta <= 187:
                d_op = abs(delta - 180)
                bono = 0
                if d_op < 6.5: bono = 20
                if d_op < 3: bono = 40
                if d_op < 2: bono = 60
                if d_op < 1: bono = 120
                puntaje += bono
    return puntaje

# --- RUTINA DE CÁLCULO ---
if iniciar_calculo:
    progreso_contenedor = st.container()
    progreso_texto = progreso_contenedor.empty()
    barra_progreso = progreso_contenedor.progress(0)
    
    ano, mes, dia = fecha_seleccionada.year, fecha_seleccionada.month, fecha_seleccionada.day
    cuerpos = ['sun', 'MOON', 'NEPTUNE_BARYCENTER', 'JUPITER_BARYCENTER', 'SATURN_BARYCENTER', 'venus', 'URANUS_BARYCENTER', 'mars', 'mercury', 'PLUTO_BARYCENTER']
    
    res_finales = [] # Lista de (nombre_obs, dataframe, ganador, hora_ganadora)
    
    num_obs = len(st.session_state.observers)
    for idx_obs, obs in enumerate(st.session_state.observers):
        # Usamos coordenadas con signo directamente (Lat Negativa = Sur, Lon Negativa = Oeste)
        observer_loc = planets['earth'] + wgs84.latlon(obs['lat'], obs['lon'])
        resultados_obs = []
        max_p = 0
        hora_p = "vacio"
        
        for minuto_dia in range(1440):
            h, m = minuto_dia // 60, minuto_dia % 60
            reloj = f"{h:02d}:{m:02d}"
            t = ts.utc(ano, mes, dia, h, m, 0)
            
            meds = [f"{ano}-{mes:02d}-{dia:02d}", reloj]
            for cuerpo in cuerpos:
                astrometric = observer_loc.at(t).observe(planets[cuerpo])
                alt, az, _ = astrometric.apparent().altaz()
                meds.extend(['{:+.2f}'.format(az.degrees), '{:+.2f}'.format(alt.degrees)])
                
            p = calcular_puntaje(meds)
            resultados_obs.append([p] + meds)
            
            if p > max_p:
                max_p, hora_p = p, reloj
                
            # Actualización UI
            if minuto_dia % 100 == 0 or minuto_dia == 1439:
                p_global = (idx_obs / num_obs) + ((minuto_dia + 1) / 1440 / num_obs)
                barra_progreso.progress(p_global)
                progreso_texto.markdown(f"**Procesando `{obs['nombre']}`...** ({idx_obs+1}/{num_obs})")

        columnas = ['PUNTAJE', 'FECHA', 'HORA', 'Sol_Z', 'Sol_H', 'Luna_Z', 'Luna_H', 'Neptuno_Z', 'Neptuno_H', 'Jupiter_Z', 'Jupiter_H', 'Saturno_Z', 'Saturno_H', 'Venus_Z', 'Venus_H', 'Urano_Z', 'Urano_H', 'Marte_Z', 'Marte_H', 'Mercurio_Z', 'Mercurio_H', 'Pluton_Z', 'Pluton_H']
        df_obs = pd.DataFrame(resultados_obs, columns=columnas)
        res_finales.append((obs['nombre'], df_obs, max_p, hora_p))
        
    barra_progreso.empty()
    progreso_texto.empty()
    st.balloons()
    
    st.markdown("### 🏆 Resultados por Observador")
    for nombre, df_res, max_p, hora_p in res_finales:
        st.markdown(f"#### 👤 {nombre}")
        st.markdown(f"""
        <div class="peak-card">
            <div class="peak-title">🚀 Hora Peak del Día</div>
            <div class="peak-value">{max_p:,} pts</div>
            <div class="peak-time">🕒 {hora_p}</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.bar_chart(data=df_res, x="HORA", y="PUNTAJE", color="#FFD700", height=200, use_container_width=True)
        st.divider()

elif iniciar_mes:
    progreso_contenedor = st.container()
    progreso_texto = progreso_contenedor.empty()
    barra_progreso = progreso_contenedor.progress(0)
    
    ano, mes = fecha_seleccionada.year, fecha_seleccionada.month
    dias_mes = calendar.monthrange(ano, mes)[1]
    cuerpos = ['sun', 'MOON', 'NEPTUNE_BARYCENTER', 'JUPITER_BARYCENTER', 'SATURN_BARYCENTER', 'venus', 'URANUS_BARYCENTER', 'mars', 'mercury', 'PLUTO_BARYCENTER']
    
    res_mensuales = [] # Lista de (nombre_obs, lista_dias)

    num_obs = len(st.session_state.observers)
    for idx_obs, obs in enumerate(st.session_state.observers):
        # Usamos coordenadas con signo directamente
        observer_loc = planets['earth'] + wgs84.latlon(obs['lat'], obs['lon'])
        dias_obs = []
        
        for d in range(1, dias_mes + 1):
            max_dia = 0
            hora_dia = "vacio"
            
            # Progress update
            p_global = (idx_obs / num_obs) + (d / dias_mes / num_obs)
            barra_progreso.progress(p_global)
            progreso_texto.markdown(f"**Escaneando `{obs['nombre']}`...** Día {d}/{dias_mes}")

            for minuto_dia in range(1440):
                h, m = minuto_dia // 60, minuto_dia % 60
                t = ts.utc(ano, mes, d, h, m, 0)
                meds = ["-", "-"] # Fecha/Hora ficticia
                for cuerpo in cuerpos:
                    astrometric = observer_loc.at(t).observe(planets[cuerpo])
                    alt, az, _ = astrometric.apparent().altaz()
                    meds.extend(['{:+.2f}'.format(az.degrees), '{:+.2f}'.format(alt.degrees)])
                
                p = calcular_puntaje(meds)
                if p > max_dia:
                    max_dia, hora_dia = p, f"{h:02d}:{m:02d}"
            
            dias_obs.append({"FECHA": f"{ano}-{mes:02d}-{d:02d}", "SCORE": max_dia, "HORA": hora_dia})
            
        res_mensuales.append((obs['nombre'], dias_obs))

    barra_progreso.empty()
    progreso_texto.empty()
    st.balloons()
    
    st.markdown(f"### 📅 Picos Mensuales por Observador")
    for nombre, dias in res_mensuales:
        df_m = pd.DataFrame(dias)
        super_max = df_m["SCORE"].max()
        fila_max = df_m[df_m["SCORE"] == super_max].iloc[0]
        
        st.markdown(f"#### 👤 {nombre}")
        st.markdown(f"""
        <div class="peak-card" style="border-left-color: #00FF7F;">
            <div class="peak-title" style="color: #00FF7F;">👑 Súper Peak Mensual</div>
            <div class="peak-value">{super_max:,} pts</div>
            <div class="peak-time">📅 {fila_max['FECHA']} a las 🕒 {fila_max['HORA']}</div>
        </div>
        """, unsafe_allow_html=True)
        st.divider()

else:
    st.info("👈 Configura tus observadores en la barra lateral y presiona un botón.")
