import streamlit as st
import pandas as pd
import io

# --- Título e Configuração ---
st.set_page_config(page_title="Tratador de Relatórios", page_icon="📊")
st.title("📊 Sistema de Tratamento de Ocorrências")
st.markdown("Faça upload do arquivo CSV bruto e baixe a versão formatada em Excel.")

# --- Upload do Arquivo ---
uploaded_file = st.file_uploader("Escolha o arquivo CSV (ponto e vírgula)", type=["csv"])

if uploaded_file is not None:
    st.success("Arquivo carregado com sucesso!")
    
    if st.button("Processar e Gerar Tabela"):
        with st.spinner('Tratando dados e formatando Excel...'):
            try:
                # 1. Leitura
                try:
                    df = pd.read_csv(uploaded_file, sep=';', encoding='utf-8-sig')
                except:
                    uploaded_file.seek(0)
                    df = pd.read_csv(uploaded_file, sep=';', encoding='latin1')

                # 2. Tratamento
                df.columns = df.columns.str.strip()
                
                if 'CLIENTE' not in df.columns:
                    st.error("Erro: Coluna 'CLIENTE' não encontrada. Verifique o arquivo.")
                    st.stop()

                df['Numero_Minuta'] = df['CLIENTE'].str.extract(r'Minuta:\s*(\d+)')
                df['Numero_Minuta'] = df['Numero_Minuta'].ffill()
                df_final = df[~df['CLIENTE'].str.contains('Minuta:', na=False)].copy()

                cols_possiveis = ['Numero_Minuta', 'CLIENTE', 'OCORRÊNCIA', 'OCORRENCIA', 'DATA DA OCORRÊNCIA', 'HORA']
                cols_existentes = [c for c in cols_possiveis if c in df_final.columns]
                df_final = df_final[cols_existentes]

                # --- 3. Geração do Excel Formatado (MUDANÇA AQUI) ---
                buffer = io.BytesIO()
                
                # Usamos o 'xlsxwriter' como engine para ter controle visual
                with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
                    df_final.to_excel(writer, index=False, sheet_name='Relatorio')
                    
                    # Acessar objetos do xlsxwriter para formatar
                    workbook = writer.book
                    worksheet = writer.sheets['Relatorio']
                    
                    # Pegar número de linhas e colunas
                    (max_row, max_col) = df_final.shape
                    
                    # Criar uma lista de cabeçalhos para a tabela
                    column_settings = [{'header': column} for column in df_final.columns]
                    
                    # Adicionar a estrutura de Tabela do Excel (com filtros e cores)
                    worksheet.add_table(0, 0, max_row, max_col - 1, {
                        'columns': column_settings,
                        'style': 'Table Style Medium 2', # Estilo azul padrão do Excel
                        'name': 'TabelaDados'
                    })
                    
                    # Ajustar largura das colunas automaticamente
                    for i, col in enumerate(df_final.columns):
                        # Calcula a largura baseada no maior texto da coluna ou no cabeçalho
                        # (O +2 é uma margem de respiro)
                        max_len = max(
                            df_final[col].astype(str).map(len).max(),
                            len(col)
                        ) + 2
                        worksheet.set_column(i, i, max_len)

                buffer.seek(0)
                
                # --- Exibir Prévia ---
                st.write("### Prévia do Resultado:")
                st.dataframe(df_final.head())

                # --- Botão de Download (Mime type alterado para Excel) ---
                st.download_button(
                    label="📥 Baixar Tabela Excel Formatada",
                    data=buffer,
                    file_name="Relatorio_Formatado.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            except Exception as e:
                st.error(f"Ocorreu um erro ao processar: {e}")