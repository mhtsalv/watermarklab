import streamlit as st
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import io
import os
import base64

# Configuração da Página (sem barra lateral)
st.set_page_config(
    page_title="WATERMARK lab | Variáveis Complexas",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==============================================================================
# CSS PERSONALIZADO — VERDE MENTA (#3EEB98), UPLOAD CENTRALIZADO E SEM CINZA
# ==============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Jersey+25&display=swap');

    :root {
        --primary-color: #3EEB98 !important;
        accent-color: #3EEB98 !important;
    }

    /* Remove completamente o menu lateral e o botão de recolher */
    [data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] {
        display: none !important;
    }

    /* Fundo com gradiente radial verde + padrão diagonal sutil de watermark */
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #030A05 !important;
        background-image:
            radial-gradient(circle at 50% 42%, rgba(0, 130, 50, 0.42) 0%, rgba(0, 65, 22, 0.28) 42%, rgba(2, 8, 4, 0.98) 85%),
            repeating-linear-gradient(
                -22deg,
                rgba(52, 235, 150, 0.025) 0px,
                rgba(52, 235, 150, 0.025) 1px,
                transparent 1px,
                transparent 36px
            ) !important;
        color: #FFFFFF !important;
        font-family: 'Inter', sans-serif !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Contêiner central mais compacto e padding menor em TODAS as páginas */
    .block-container {
        max-width: 920px !important;
        padding-top: 1.2rem !important;
        padding-bottom: 1.8rem !important;
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
        margin-left: auto !important;
        margin-right: auto !important;
        text-align: center !important;
    }

    [data-testid="stVerticalBlock"],
    [data-testid="stElementContainer"] {
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
        gap: 0.45rem !important;
    }

    /* Títulos mais compactos e centralizados (sem esticar horizontalmente) */
    h1 {
        font-family: 'Jersey 25', sans-serif !important;
        font-size: 2.15rem !important;
        line-height: 1.15 !important;
        letter-spacing: 0.03em !important;
        color: #FFFFFF !important;
        text-align: center !important;
        max-width: 720px !important;
        margin: 0 auto 0.6rem auto !important;
    }

    h2, h3, .jersey-title {
        font-family: 'Jersey 25', sans-serif !important;
        font-size: 1.65rem !important;
        letter-spacing: 0.03em !important;
        color: #FFFFFF !important;
        text-align: center !important;
        width: 100% !important;
    }

    h1 a, h2 a, h3 a, [data-testid="stHeaderActionElements"] {
        display: none !important;
    }

    .subtitulo-hero {
        font-family: 'Jersey 25', sans-serif !important;
        font-size: 1.45rem !important;
        color: #4EF59E !important;
        text-align: center !important;
        letter-spacing: 0.06em;
        margin-top: 2px;
        margin-bottom: 52px;
        text-transform: uppercase;
        width: 100%;
    }

    .desc-central {
        text-align: center !important;
        max-width: 640px;
        margin: 0 auto 18px auto !important;
        font-size: 0.96rem;
        color: #D7EFE0 !important;
    }

    .titulo-secao-centro {
        text-align: center !important;
        font-weight: 700 !important;
        font-size: 1.02rem !important;
        margin-bottom: 10px !important;
        color: #E8F5EC !important;
    }

    /* ==========================================================================
       TODOS OS BOTÕES EM #3EEB98 ARREDONDADO E TEXTO PERFEITAMENTE CENTRALIZADO
       ========================================================================== */
    div.stButton,
    div.stDownloadButton,
    .stElementContainer:has(button) {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
    }

    div.stButton > button,
    div.stDownloadButton > button,
    [data-testid="stFileUploaderDropzone"] button,
    button[data-testid="stBaseButton-secondary"] {
        background-color: #3EEB98 !important;
        color: #032B14 !important;
        border: none !important;
        border-radius: 999px !important;
        padding: 0.58rem 2.1rem !important;
        font-family: 'Jersey 25', sans-serif !important;
        font-size: 1.4rem !important;
        letter-spacing: 0.04em !important;
        text-transform: uppercase !important;
        white-space: nowrap !important;
        box-shadow: 0 6px 22px rgba(62, 235, 152, 0.25) !important;
        transition: all 0.2s ease !important;
        width: fit-content !important;
        min-width: unset !important;
        max-width: 94vw !important;
        margin: 0 auto !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 0 !important;
        text-align: center !important;
    }

    div.stButton > button:hover,
    div.stDownloadButton > button:hover,
    [data-testid="stFileUploaderDropzone"] button:hover,
    button[data-testid="stBaseButton-secondary"]:hover {
        background-color: #6BFFB8 !important;
        color: #021D0D !important;
        transform: translateY(-2px) scale(1.02) !important;
        box-shadow: 0 10px 28px rgba(62, 235, 152, 0.42) !important;
    }

    div.stButton > button p,
    div.stDownloadButton > button p,
    [data-testid="stFileUploaderDropzone"] button p,
    button[data-testid="stBaseButton-secondary"] p,
    [data-testid="stFileUploaderDropzone"] button span {
        font-family: 'Jersey 25', sans-serif !important;
        font-size: 1.4rem !important;
        color: #032B14 !important;
        margin: 0 !important;
        padding: 0 !important;
        white-space: nowrap !important;
        text-align: center !important;
    }

    /* ==========================================================================
       UPLOAD COMPACTO E COM O TEXTO 'UPLOAD' CENTRALIZADO NO QUADRADO/PÍLULA
       ========================================================================== */
    [data-testid="stFileUploaderDropzone"] button [data-testid="stIconMaterial"],
    [data-testid="stFileUploaderDropzone"] button svg,
    [data-testid="stFileUploaderDropzone"] button > span:not(:last-child),
    [data-testid="stFileUploaderDropzone"] button > div:not(:last-child) {
        display: none !important;
        width: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    [data-testid="stFileUploaderDropzone"] small,
    [data-testid="stFileUploaderDropzoneInstructions"] {
        display: none !important;
    }

    [data-testid="stFileUploader"] {
        width: fit-content !important;
        max-width: 100% !important;
        margin: 0 auto !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
    }

    [data-testid="stFileUploader"] > section {
        width: fit-content !important;
        margin: 0 auto !important;
        display: flex !important;
        justify-content: center !important;
    }

    [data-testid="stFileUploader"] label,
    [data-testid="stWidgetLabel"] {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        text-align: center !important;
        width: 100% !important;
        margin-bottom: 6px !important;
    }

    /* Caixa traseira do upload ajustada ao tamanho exato do botão */
    [data-testid="stFileUploaderDropzone"] {
        display: inline-flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        width: fit-content !important;
        min-height: unset !important;
        padding: 0.42rem !important;
        background-color: #031E0C !important;
        border: none !important;
        border-radius: 999px !important;
        margin: 0 auto !important;
    }

    [data-testid="stFileUploaderFile"] {
        background-color: #031E0C !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 8px 14px !important;
        margin-top: 8px !important;
        color: #FFFFFF !important;
    }

    /* ==========================================================================
       ELIMINA TODO O VERMELHO E CINZA NATIVO -> VERDE MENTA (#3EEB98) E VERDE ESCURO
       ========================================================================== */
    [data-testid="stRadio"] {
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        width: 100% !important;
        margin: 0 auto !important;
    }

    [data-testid="stRadio"] > div[role="radiogroup"] {
        display: flex !important;
        flex-direction: column !important;
        align-items: flex-start !important;
        background-color: #031E0C !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 14px 22px !important;
        margin: 4px auto 0 auto !important;
    }

    [data-testid="stRadio"] [data-baseweb="radio"] > div:first-child {
        border-color: #3EEB98 !important;
        background-color: #031E0C !important;
    }

    [data-testid="stRadio"] [data-baseweb="radio"][aria-checked="true"] > div:first-child,
    [data-testid="stRadio"] [data-baseweb="radio"] > div:first-child[style*="background"] {
        background-color: #3EEB98 !important;
        border-color: #3EEB98 !important;
    }

    [data-testid="stRadio"] [data-baseweb="radio"] > div:first-child > div {
        background-color: #032B14 !important;
    }

    /* Slider (sobrescreve o vermelho inline do Streamlit por #3EEB98) */
    [data-testid="stSlider"] {
        width: 100% !important;
        max-width: 400px !important;
        margin: 0 auto !important;
    }

    [data-testid="stSlider"] div[role="slider"] {
        background-color: #3EEB98 !important;
        border: 2px solid #3EEB98 !important;
        box-shadow: 0 0 10px rgba(62, 235, 152, 0.55) !important;
    }

    [data-testid="stSlider"] div[data-testid="stSliderThumbValue"] {
        color: #3EEB98 !important;
        font-weight: 700 !important;
    }

    /* Barra preenchida e trilha do slider */
    [data-testid="stSlider"] [data-baseweb="slider"] > div > div {
        background-color: #063818 !important;
    }

    [data-testid="stSlider"] [data-baseweb="slider"] > div > div > div:first-child {
        background: #3EEB98 !important;
        background-color: #3EEB98 !important;
    }

    /* Selectbox (caixa fechada e menu aberto em verde escuro, ZERO cinza) */
    [data-testid="stSelectbox"] {
        width: 100% !important;
        max-width: 400px !important;
        margin: 0 auto !important;
    }

    [data-testid="stSelectbox"] div[data-baseweb="select"],
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div > div {
        background-color: #031E0C !important;
        border: none !important;
        border-radius: 12px !important;
        color: #E8F5EC !important;
        box-shadow: none !important;
    }

    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    div[data-baseweb="menu"],
    ul[role="listbox"] {
        background-color: #031E0C !important;
        border: none !important;
        border-radius: 12px !important;
    }

    ul[role="listbox"] li[role="option"] {
        background-color: #031E0C !important;
        color: #E8F5EC !important;
    }

    ul[role="listbox"] li[role="option"]:hover,
    ul[role="listbox"] li[aria-selected="true"] {
        background-color: #0A4D23 !important;
        color: #3EEB98 !important;
    }

    /* Métricas e tabelas sem borda e em verde escuro */
    [data-testid="stMetric"],
    [data-testid="stDataFrame"],
    [data-testid="stDataFrame"] > div {
        background-color: #031E0C !important;
        border: none !important;
        border-radius: 12px !important;
        color: #FFFFFF !important;
    }

    [data-testid="stImageCaption"],
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] {
        text-align: center !important;
        justify-content: center !important;
    }

    p, label, span {
        color: #E8F5EC !important;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# UTILITÁRIO PARA CARREGAR IMAGENS LOCAIS EM BASE64
# ==============================================================================
def carregar_img_base64(caminhos_possiveis):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for rel_path in caminhos_possiveis:
        full_path = os.path.join(base_dir, rel_path)
        if os.path.exists(full_path):
            with open(full_path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    return None

LOGO_WATERMARK_B64 = carregar_img_base64([
    os.path.join("images", "group 35.png"),
    os.path.join("images", "Group 35.png"),
    os.path.join("images", "group_35.png"),
])

LOGO_UFC_B64 = carregar_img_base64([
    os.path.join("images", "group 38.png"),
    os.path.join("images", "Group 38.png"),
    os.path.join("images", "group_38.png"),
])

# ==============================================================================
# VALIDAÇÃO DE FORMATO (APENAS JPEG E PNG)
# ==============================================================================
def validar_imagem_enviada(uploaded_file, rotulo="arquivo"):
    if uploaded_file is None:
        return False
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in [".jpg", ".jpeg", ".png"]:
        st.markdown(f"""
        <div style="
            background-color: #031E0C;
            border-radius: 12px;
            padding: 12px 18px;
            max-width: 420px;
            margin: 10px auto;
            text-align: center;
            color: #3EEB98;
            font-weight: 600;
        ">
            Formato não aceito em <b>{rotulo}</b> ({ext or 'desconhecido'}).<br>
            Envie apenas imagens nos formatos <b>JPEG (.jpg / .jpeg)</b> ou <b>PNG (.png)</b>.
        </div>
        """, unsafe_allow_html=True)
        return False
    return True

# ==============================================================================
# ESTADO DA SESSÃO (NAVEGAÇÃO ENTRE TELAS E BOTÕES DE AÇÃO)
# ==============================================================================
if "tela_atual" not in st.session_state:
    st.session_state.tela_atual = "inicio"

for chave in ["exec_tela1", "exec_tela2", "exec_tela3"]:
    if chave not in st.session_state:
        st.session_state[chave] = False

def ir_para(nome_tela):
    st.session_state.tela_atual = nome_tela

# ==============================================================================
# FUNÇÕES MATEMÁTICAS (DFT 2D, PLANO COMPLEXO E MÉTRICAS)
# ==============================================================================
def carregar_imagem(uploaded_file, tamanho=(512, 512)):
    img = Image.open(uploaded_file).convert("RGB")
    img = img.resize(tamanho, Image.Resampling.LANCZOS)
    rgb = np.array(img)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    return rgb, gray

def gerar_marca_padrao(texto="UFC 2026", tamanho=(512, 512)):
    img = Image.new("L", tamanho, 0)
    draw = ImageDraw.Draw(img)
    w, h = tamanho
    try:
        fonte = ImageFont.truetype("arial.ttf", 34)
    except Exception:
        fonte = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), texto, font=fonte)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    # Posiciona na banda de média frequência (raio ~135px do centro)
    draw.text(((w - tw) // 2, int(h * 0.23) - th // 2), texto, fill=255, font=fonte)
    arr = np.array(img, dtype=np.float32) / 255.0
    # Afina os traços para evitar interferência construtiva (ondulação na foto)
    kernel = np.ones((2, 2), np.uint8)
    arr = cv2.erode(arr, kernel, iterations=1)
    return arr

def preparar_mascara_simetria(marca_binaria, modo_simetria):
    h, w = marca_binaria.shape
    mascara = np.zeros((h, w), dtype=np.float32)

    # Se a imagem enviada tiver fundo claro (média > 0.5), inverte para pegar só o desenho
    if np.mean(marca_binaria) > 0.5:
        marca_binaria = 1.0 - marca_binaria

    # Binariza para remover ruído de fundo da marca
    marca_limpa = (marca_binaria > 0.25).astype(np.float32)

    # Filtro Passa-Banda de MÉDIA FREQUÊNCIA (85px < raio < 195px do centro DC 256,256)
    # Garante matematicamente que NADA seja injetado na baixa frequência (< 85px)
    y, x = np.ogrid[:h, :w]
    cy, cx = h // 2, w // 2
    dist = np.sqrt((x - cx)**2 + (y - cy)**2)
    banda_media = ((dist >= 85) & (dist <= 195)).astype(np.float32)

    if modo_simetria == "Sem Simetria (Erro Matemático)":
        mascara[:h//2, :] = (marca_limpa * banda_media)[:h//2, :]

    elif modo_simetria == "Simetria Conjugada Simples (Anel)":
        # Espelha ponto a ponto no plano complexo: F(-u, -v) = conj(F(u, v)) apenas na média frequência
        metade_sup = (marca_limpa * banda_media)[:h//2, :]
        mascara[:h//2, :] = metade_sup
        mascara[h//2:, :] = np.rot90(metade_sup, 2)

    elif modo_simetria == "Simetria Diagonal Cruzada (Resistente a Corte)":
        # Redimensiona a marca para os dois quadrantes superiores em diagonal dentro da banda média
        marca_pequena = cv2.resize(marca_limpa[:h//2, :], (160, 80), interpolation=cv2.INTER_NEAREST)
        metade_sup = np.zeros((h // 2, w), dtype=np.float32)
        metade_sup[85:165, 65:225] = marca_pequena
        metade_sup[85:165, 287:447] = marca_pequena
        metade_sup = metade_sup * banda_media[:h//2, :]

        mascara[:h//2, :] = metade_sup
        mascara[h//2:, :] = np.rot90(metade_sup, 2)

    return mascara

def calcular_dft(gray_img):
    f = np.fft.fft2(gray_img.astype(np.float32))
    fshift = np.fft.fftshift(f)
    magnitude = np.abs(fshift)
    fase = np.angle(fshift)
    return fshift, magnitude, fase

def visualizar_espectro(magnitude):
    spec = np.log1p(magnitude)
    spec = cv2.normalize(spec, None, 0, 255, cv2.NORM_MINMAX)
    return spec.astype(np.uint8)

def visualizar_fase(fase):
    ph = cv2.normalize(fase, None, 0, 255, cv2.NORM_MINMAX)
    return ph.astype(np.uint8)

def aplicar_watermark(rgb, gray, mascara_marca, alpha):
    ycrcb = cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb).astype(np.float32)
    y_canal = ycrcb[:, :, 0]

    # 1. Transformada Direta no canal Y real
    _, mag, fase = calcular_dft(y_canal)

    # 2. Inserção Perceptual (Cox et al.): escala proporcional à energia local + piso suave
    # Calibrado para manter PSNR > 38 dB em alpha = 15..30 e resistir ao JPEG 60%
    ganho_relativo = alpha * 0.18
    piso_minimo = alpha * 950.0
    mag_marcada = mag + mascara_marca * (mag * ganho_relativo + piso_minimo)

    # 3. Reconstrução via Fórmula de Euler: |F'| * e^(i * fase)
    fshift_marcado = mag_marcada * np.exp(1j * fase)

    # 4. Transformada Inversa
    y_marcado = np.real(np.fft.ifft2(np.fft.ifftshift(fshift_marcado)))
    y_marcado = np.clip(y_marcado, 0, 255)

    ycrcb[:, :, 0] = y_marcado
    rgb_marcada = cv2.cvtColor(ycrcb.astype(np.uint8), cv2.COLOR_YCrCb2RGB)
    gray_marcada = y_marcado.astype(np.uint8)

    return rgb_marcada, gray_marcada, mag, mag_marcada

def calcular_psnr(orig, mod):
    mse = np.mean((orig.astype(np.float64) - mod.astype(np.float64)) ** 2)
    if mse == 0:
        return 100.0
    return 10 * np.log10((255.0 ** 2) / mse)

def to_bytes(arr):
    img = Image.fromarray(arr)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

# ==============================================================================
# COMPONENTES VISUAIS (LOGO GROUP 35 + RODAPÉ UFC GROUP 38)
# ==============================================================================
def render_logo_principal(largura_px=420, margem_top=14):
    if LOGO_WATERMARK_B64:
        st.markdown(f"""
        <div style="display:flex; justify-content:center; align-items:center; width:100%; margin-top:{margem_top}px; margin-bottom:8px;">
            <img src="data:image/png;base64,{LOGO_WATERMARK_B64}" style="width:{largura_px}px; max-width:90%; height:auto; display:block;" alt="WATERMARK lab">
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown('<h1 style="font-size:3.5rem;">WATERMARK lab</h1>', unsafe_allow_html=True)

def render_rodape_ufc():
    logo_html = ""
    if LOGO_UFC_B64:
        logo_html = f'<img src="data:image/png;base64,{LOGO_UFC_B64}" style="width:140px; max-width:50%; height:auto; margin-bottom:8px; display:block;" alt="Universidade Federal do Ceará">'

    st.markdown(f"""
    <div style="margin-top: 72px; width: 100%; text-align: center; display: flex; flex-direction: column; align-items: center; justify-content: center;">
        {logo_html}
        <div style="font-family: 'Inter', sans-serif; font-size: 0.76rem; color: #B4D1C2; letter-spacing: 0.01em;">
            Desenvolvido por: Jhennifer Karolayne, Nicole Souza e Marcelo Henrique
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_cabecalho_interno(titulo_pagina):
    render_logo_principal(largura_px=220, margem_top=0)
    st.title(titulo_pagina)
    if st.button("← VOLTAR AO INÍCIO"):
        ir_para("inicio")
        st.rerun()
    st.write("")

# ==============================================================================
# TELA 0: PÁGINA INICIAL CENTRALIZADA
# ==============================================================================
if st.session_state.tela_atual == "inicio":
    render_logo_principal(largura_px=440, margem_top=24)
    st.markdown('<div class="subtitulo-hero">OLHAR ESPECÍFICO PARA SUA IMAGEM</div>', unsafe_allow_html=True)

    if st.button("RAIO-X COMPLETO"):
        ir_para("raiox")
        st.rerun()
    if st.button("CRIPTOGRAFE SUA IMAGEM"):
        ir_para("criptografar")
        st.rerun()
    if st.button("VERIFICAR IMAGEM"):
        ir_para("verificar")
        st.rerun()

    render_rodape_ufc()

# ==============================================================================
# TELA 1: RAIO-X COMPLETO (4 PARTES + MATRIZES)
# ==============================================================================
elif st.session_state.tela_atual == "raiox":
    render_cabecalho_interno("RAIO-X COMPLETO — MATRIZES E DFT 2D")
    st.markdown('<p class="desc-central">Suba uma imagem para fazer a análise via DFT 2D e Escala de Cinza.</p>', unsafe_allow_html=True)

    arquivo = st.file_uploader(
        "Suba uma imagem (JPEG ou PNG)",
        on_change=lambda: st.session_state.update({"exec_tela1": False})
    )

    if validar_imagem_enviada(arquivo, "Imagem"):
        st.write("")
        if st.button("▶ COMEÇAR ANÁLISE"):
            st.session_state.exec_tela1 = True

        if st.session_state.exec_tela1:
            rgb, gray = carregar_imagem(arquivo)
            fshift, mag, fase = calcular_dft(gray)

            st.markdown("---")
            st.subheader("RESULTADOS DA ANÁLISE")
            st.write("")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.image(rgb, caption="1. Original (RGB)", use_container_width=True)
            with col2:
                st.image(gray, caption="2. Escala de Cinza (Matriz Real)", use_container_width=True)
            with col3:
                st.image(visualizar_espectro(mag), caption="3. DFT 2D: Magnitude |F|", use_container_width=True)
            with col4:
                st.image(visualizar_fase(fase), caption="4. DFT 2D: Fase (Ângulo φ)", use_container_width=True)

            st.markdown("---")
            st.subheader("MATRIZES")
            st.write("")

            m1, m2 = st.columns(2)
            with m1:
                st.markdown('<div class="titulo-secao-centro">Domínio Espacial — Pixels Reais</div>', unsafe_allow_html=True)
                st.dataframe(gray[250:256, 250:256], use_container_width=True)
            with m2:
                st.markdown('<div class="titulo-secao-centro">Domínio da Frequência — Números Complexos</div>', unsafe_allow_html=True)
                amostra_complexa = np.vectorize(lambda z: f"{z.real:.0f} {z.imag:+.0f}j")(fshift[253:259, 253:259])
                st.dataframe(amostra_complexa, use_container_width=True)

    render_rodape_ufc()

# ==============================================================================
# TELA 2: CRIPTOGRAFE SUA IMAGEM (COMPARATIVO + TABELAS)
# ==============================================================================
elif st.session_state.tela_atual == "criptografar":
    render_cabecalho_interno("CRIPTOGRAFE SUA IMAGEM — WATERMARK NO PLANO COMPLEXO")
    st.markdown('<p class="desc-central">Configure a imagem, a marca d\'água, a regra de simetria e clique em <b>Começar Inserção</b>.</p>', unsafe_allow_html=True)

    c_up1, c_up2 = st.columns(2)
    with c_up1:
        arq_host = st.file_uploader(
            "1. Suba a Imagem Principal",
            key="host",
            on_change=lambda: st.session_state.update({"exec_tela2": False})
        )
        host_ok = validar_imagem_enviada(arq_host, "Imagem Principal")

    with c_up2:
        arq_wm = st.file_uploader(
            "2. Suba a Marca d'Água (Opcional — usa 'UFC 2026' se vazio)",
            key="wm"
        )
        wm_ok = True if arq_wm is None else validar_imagem_enviada(arq_wm, "Marca d'Água")

    st.write("")
    c_cfg1, c_cfg2 = st.columns(2)
    with c_cfg1:
        simetria = st.selectbox(
            "Regra de Simetria no Plano Complexo:",
            [
                "Simetria Conjugada Simples (Anel)",
                "Simetria Diagonal Cruzada (Resistente a Corte)",
                "Sem Simetria (Erro Matemático)"
            ]
        )
    with c_cfg2:
        alpha = st.slider("Fator de Força (α) — Balanço Invisibilidade × Robustez", 1, 60, 15)

    if host_ok and wm_ok:
        st.write("")
        if st.button("▶ COMEÇAR INSERÇÃO"):
            st.session_state.exec_tela2 = True

        if st.session_state.exec_tela2:
            rgb, gray = carregar_imagem(arq_host)

            if arq_wm:
                _, wm_gray = carregar_imagem(arq_wm)
                marca_base = wm_gray.astype(np.float32) / 255.0
            else:
                marca_base = gerar_marca_padrao("UFC 2026")

            mascara = preparar_mascara_simetria(marca_base, simetria)
            rgb_marcada, gray_marcada, mag_orig, mag_marc = aplicar_watermark(rgb, gray, mascara, alpha)

            st.markdown("---")
            st.subheader("RESULTADOS DA CRIPTOGRAFIA")
            st.write("")

            psnr_val = calcular_psnr(gray, gray_marcada)
            pontos_injetados = int(np.sum(mascara > 0))
            col_m1, col_m2, col_m3 = st.columns(3)
            col_m1.metric("PSNR (Invisibilidade)", f"{psnr_val:.2f} dB", "Ideal > 35 dB")
            col_m2.metric("Frequências Alteradas", f"{pontos_injetados} pts", f"Fator α = {alpha}")
            col_m3.metric("Simetria", "Válida" if "Sem" not in simetria else "Violada (Duplicação)")

            st.markdown("---")
            st.subheader("COMPARATIVO VISUAL E MATEMÁTICO")
            st.write("")

            st.markdown('<div class="titulo-secao-centro">1. Comparativo Visual (Domínio RGB)</div>', unsafe_allow_html=True)
            p1_a, p1_b = st.columns(2)
            p1_a.image(rgb, caption="Original", use_container_width=True)
            p1_b.image(rgb_marcada, caption="Com Watermark Invisível", use_container_width=True)

            st.write("")
            st.markdown('<div class="titulo-secao-centro">2. Comparativo Matriz Espacial (Escala de Cinza)</div>', unsafe_allow_html=True)
            p2_a, p2_b = st.columns(2)
            p2_a.image(gray, caption="Cinza Original", use_container_width=True)
            p2_b.image(gray_marcada, caption="Cinza Marcada", use_container_width=True)

            st.write("")
            st.markdown('<div class="titulo-secao-centro">3. Comparativo no Plano Complexo (Espectro DFT 2D — Banda Média 85–195px)</div>', unsafe_allow_html=True)
            p3_a, p3_b = st.columns(2)
            p3_a.image(visualizar_espectro(mag_orig), caption="DFT Original", use_container_width=True)
            p3_b.image(visualizar_espectro(mag_marc), caption="DFT com a Marca Injetada", use_container_width=True)

            # ==================================================================
            # 4. TABELAS NUMÉRICAS: ONDE FOI INJETADO E O QUE MUDOU
            # ==================================================================
            st.markdown("---")
            st.subheader("4. AUDITORIA NUMÉRICA — ONDE FOI INJETADO E O QUE MUDOU")
            st.write("")

            coords = np.argwhere(mascara > 0)
            if len(coords) > 0:
                u0, v0 = coords[len(coords) // 4]
                u_ini = max(0, min(u0 - 2, 506))
                v_ini = max(0, min(v0 - 2, 506))

                st.markdown(
                    f'<div class="titulo-secao-centro">Domínio da Frequência |F(u, v)| — Recorte 6×6 na Coordenada Injetada (u={u_ini}..{u_ini+5}, v={v_ini}..{v_ini+5})</div>',
                    unsafe_allow_html=True
                )
                t_freq1, t_freq2 = st.columns(2)
                with t_freq1:
                    st.caption("Magnitude Original |F|")
                    st.dataframe(np.round(mag_orig[u_ini:u_ini+6, v_ini:v_ini+6], 0).astype(int), use_container_width=True)
                with t_freq2:
                    st.caption("Magnitude com Marca |F'|")
                    st.dataframe(np.round(mag_marc[u_ini:u_ini+6, v_ini:v_ini+6], 0).astype(int), use_container_width=True)

            st.write("")
            st.markdown('<div class="titulo-secao-centro">Domínio Espacial f(x, y) — Variação nos Pixels Reais (Centro 6×6)</div>', unsafe_allow_html=True)
            t_esp1, t_esp2, t_esp3 = st.columns(3)
            with t_esp1:
                st.caption("Pixels Originais")
                st.dataframe(gray[250:256, 250:256], use_container_width=True)
            with t_esp2:
                st.caption("Pixels Marcados")
                st.dataframe(gray_marcada[250:256, 250:256], use_container_width=True)
            with t_esp3:
                st.caption("Diferença (Marcado - Original)")
                diff_px = gray_marcada[250:256, 250:256].astype(int) - gray[250:256, 250:256].astype(int)
                st.dataframe(diff_px, use_container_width=True)

            st.markdown("---")
            b1, b2 = st.columns(2)
            with b1:
                st.download_button(
                    "BAIXAR IMAGEM MARCADA (PNG)",
                    data=to_bytes(rgb_marcada),
                    file_name="imagem_com_watermark.png",
                    mime="image/png"
                )
            with b2:
                _, enc = cv2.imencode(".jpg", cv2.cvtColor(rgb_marcada, cv2.COLOR_RGB2BGR), [int(cv2.IMWRITE_JPEG_QUALITY), 60])
                jpeg_rgb = cv2.cvtColor(cv2.imdecode(enc, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
                st.download_button(
                    "BAIXAR VERSÃO ATACADA (JPEG 60%)",
                    data=to_bytes(jpeg_rgb),
                    file_name="imagem_ataque_jpeg.png",
                    mime="image/png"
                )

    render_rodape_ufc()

# ==============================================================================
# TELA 3: VERIFICAR IMAGEM (EXTRAÇÃO CEGA E NÃO-CEGA)
# ==============================================================================
elif st.session_state.tela_atual == "verificar":
    render_cabecalho_interno("VERIFICAR IMAGEM — EXTRAÇÃO DA MARCA D'ÁGUA")
    st.markdown('<p class="desc-central">Suba a imagem suspeita, escolha o modo de recuperação e clique em <b>Começar Verificação</b>.</p>', unsafe_allow_html=True)

    modo_ext = st.radio(
        "Modo de Recuperação:",
        [
            "Modo Cego (Blind) — Apenas a foto suspeita (lê direto o espectro DFT)",
            "Modo Não-Cego (Non-Blind) — Subtrai a foto original para limpar a marca"
        ],
        on_change=lambda: st.session_state.update({"exec_tela3": False})
    )

    st.write("")
    if "Não-Cego" in modo_ext:
        col_e1, col_e2 = st.columns(2)
        with col_e1:
            arq_susp = st.file_uploader(
                "Suba a Imagem Suspeita / Marcada",
                key="susp",
                on_change=lambda: st.session_state.update({"exec_tela3": False})
            )
            susp_ok = validar_imagem_enviada(arq_susp, "Imagem Suspeita")
        with col_e2:
            arq_orig = st.file_uploader(
                "Suba a Imagem Original Limpa",
                key="orig_ext",
                on_change=lambda: st.session_state.update({"exec_tela3": False})
            )
            orig_ok = validar_imagem_enviada(arq_orig, "Imagem Original")
    else:
        arq_orig = None
        orig_ok = True
        arq_susp = st.file_uploader(
            "Suba a Imagem Suspeita / Marcada",
            key="susp",
            on_change=lambda: st.session_state.update({"exec_tela3": False})
        )
        susp_ok = validar_imagem_enviada(arq_susp, "Imagem Suspeita")

    if susp_ok and orig_ok:
        st.write("")
        if st.button("▶ COMEÇAR VERIFICAÇÃO"):
            st.session_state.exec_tela3 = True

        if st.session_state.exec_tela3:
            st.markdown("---")
            rgb_s, gray_s = carregar_imagem(arq_susp)
            _, mag_s, _ = calcular_dft(gray_s)

            if "Cego" in modo_ext:
                st.subheader("RESULTADOS DA INSPEÇÃO CEGA (SEM ORIGINAL)")
                st.write("")
                c1, c2 = st.columns(2)
                c1.image(rgb_s, caption="Imagem Analisada", use_container_width=True)
                c2.image(visualizar_espectro(mag_s), caption="Espectro DFT 2D (Marca visível na frequência)", use_container_width=True)

            elif "Não-Cego" in modo_ext and arq_orig:
                rgb_o, gray_o = carregar_imagem(arq_orig)
                _, mag_o, _ = calcular_dft(gray_o)

                diff_mag = np.maximum(mag_s - mag_o, 0)
                marca_recuperada = cv2.normalize(np.log1p(diff_mag), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

                st.subheader("RESULTADOS DA EXTRAÇÃO NÃO-CEGA (SUBTRAÇÃO NO PLANO COMPLEXO)")
                st.write("")
                c1, c2, c3 = st.columns(3)
                c1.image(rgb_o, caption="Original Limpa", use_container_width=True)
                c2.image(rgb_s, caption="Imagem Marcada", use_container_width=True)
                c3.image(marca_recuperada, caption="Marca Extraída (|F'| - |F|)", use_container_width=True)

    render_rodape_ufc()