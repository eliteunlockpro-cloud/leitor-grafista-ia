import streamlit as st
import yfinance as yf
import pandas as pd
import mplfinance as mpf
from PIL import Image
from google import genai

st.set_page_config(page_title="Leitor Grafista IA", page_icon="🕯️")
st.title("🕯️ Leitor Grafista IA (SMC • Wyckoff • Elliott)")
st.caption("Análise visual candle a candle (ferramenta educacional).")

ativo = st.text_input("Ativo (^BVSP para Ibovespa/WIN ou BOVA11.SA):", "^BVSP")
periodo = st.selectbox("Período:", ["5d", "1mo", "3mo"], index=0)
intervalo = st.selectbox("Tempo gráfico (Candle):", ["15m", "60m", "1d"], index=0)

if ativo:
    dados = yf.download(ativo, period=periodo, interval=intervalo, progress=False)
    
    if not dados.empty:
        if isinstance(dados.columns, pd.MultiIndex):
            dados.columns = dados.columns.get_level_values(0)
        
        dados_recentes = dados.tail(45).copy()

        caminho_img = "grafico_candles.png"
        mpf.plot(
            dados_recentes,
            type="candle",
            style="charles",
            volume=True,
            title=f"{ativo} ({intervalo})",
            savefig=dict(fname=caminho_img, dpi=150, bbox_inches="tight")
        )

        st.image(caminho_img, caption=f"Últimos 45 candles de {ativo}", use_container_width=True)

        if st.button("Analisar Candles (SMC + Wyckoff + Elliott)"):
            with st.spinner("Lendo estrutura candle a candle..."):
                cliente_ia = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                imagem_grafico = Image.open(caminho_img)

                prompt = (
                    f"Atue como um grafista institucional especialista em SMC (Smart Money Concepts), "
                    f"Método Wyckoff e Ondas de Elliott. Analise a imagem do gráfico de candles e os últimos preços de {ativo} ({intervalo}):\n"
                    f"{dados_recentes[['Open', 'High', 'Low', 'Close', 'Volume']].tail(12).to_string()}\n\n"
                    f"Entregue uma leitura técnica candle a candle:\n"
                    f"1. SMC: Estrutura (BOS/CHoCH), liquidez, Order Blocks e Fair Value Gaps.\n"
                    f"2. Wyckoff: Relação volume x preço e fase provável (Acumulação/Distribuição/Spring/Upthrust).\n"
                    f"3. Elliott: Contagem de ondas provável no movimento visível.\n"
                    f"4. Plano de Estudo: Região técnica de entrada, Stop Loss técnico (invalidação) e Alvo (Gain)."
                )

                resposta = cliente_ia.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=[imagem_grafico, prompt]
                )
                st.markdown(resposta.text)

        pergunta = st.text_input("Ou pergunte algo específico sobre este gráfico:")
        if pergunta:
            with st.spinner("Analisando..."):
                cliente_ia = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                imagem_grafico = Image.open(caminho_img)
                contexto = f"Analise o gráfico anexo de {ativo} ({intervalo}) e responda: {pergunta}"
                resposta = cliente_ia.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=[imagem_grafico, contexto]
                )
                st.write(resposta.text)
    else:
        st.error("Sem dados para essa combinação. Tente período '1mo' e candle '60m' ou '1d'.")
