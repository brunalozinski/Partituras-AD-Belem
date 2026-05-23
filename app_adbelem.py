# =============================================================
# APLICATIVO: Repositório de Partituras - AD Belém
# DISCIPLINA: Extensão Universitária - Ciência da Computação
# UNIVERSIDADE: UNIP - Campus Alphaville
# ANO: 2026
# =============================================================
# Este app foi feito com Streamlit, uma biblioteca Python que
# transforma scripts em páginas web de forma simples.
# Para rodar: streamlit run app_adbelem.py
# =============================================================

import streamlit as st   # biblioteca principal da interface web
from pathlib import Path  # para trabalhar com pastas e arquivos
import base64             # para exibir PDFs no navegador
from itertools import groupby  # para agrupar arquivos por categoria

# =============================================================
# CONFIGURAÇÃO INICIAL DA PÁGINA
# =============================================================
# Define o título da aba do navegador, ícone e layout
st.set_page_config(
    page_title="AD Belém – Partituras",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================
# ESTILO VISUAL (CSS)
# =============================================================
# Este bloco define cores, fontes e o visual dos elementos da página.
# CSS é uma linguagem de estilo usada em páginas web.
st.markdown("""
<style>
    /* Importa fontes do Google */
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=DM+Sans:wght@400;500;600&display=swap');

    /* Aplica a fonte em todo o app */
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Cabeçalho azul no topo da página */
    .cabecalho {
        background: linear-gradient(135deg, #1a3a5c, #2d6a9f, #1a3a5c);
        color: white;
        padding: 1.8rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        display: flex;
        align-items: center;
        gap: 1rem;
        box-shadow: 0 8px 32px rgba(26,58,92,0.3);
    }
    .cabecalho h1 {
        font-family: 'Playfair Display', serif;
        font-size: 1.9rem;
        margin: 0;
    }
    .cabecalho p {
        margin: 0.2rem 0 0 0;
        opacity: 0.85;
        font-size: 0.9rem;
    }

    /* Card de estatística (total de partituras, PDFs etc.) */
    .card-stat {
        background: white;
        border: 1px solid #e8edf2;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        text-align: center;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    }
    .card-stat .numero {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1a3a5c;
        font-family: 'Playfair Display', serif;
        line-height: 1;
    }
    .card-stat .rotulo {
        font-size: 0.85rem;
        color: #6b7a8d;
        margin-top: 0.3rem;
        font-weight: 500;
    }

    /* Card de cada categoria na tela inicial */
    .card-categoria {
        background: white;
        border: 1px solid #e8edf2;
        border-radius: 14px;
        padding: 1.3rem 1.4rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }

    /* Etiqueta de categoria (ex: "1 HINOS HARPA") */
    .etiqueta {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        background: #e8edf2;
        color: #1a3a5c;
    }

    /* Etiqueta de subpasta (ex: "01", "125") */
    .etiqueta-sub {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
        background: #f0f4f8;
        color: #4a6280;
        font-family: monospace;
    }

    /* Título de cada partitura na lista */
    .titulo-partitura {
        font-weight: 600;
        font-size: 0.98rem;
        color: #1a3a5c;
        margin-bottom: 0.2rem;
    }

    /* Informações secundárias (tipo, tamanho) */
    .info-partitura {
        font-size: 0.81rem;
        color: #6b7a8d;
    }

    /* Aviso quando a pasta não é encontrada */
    .aviso {
        background: #fffbea;
        border: 1px solid #f0d060;
        border-radius: 10px;
        padding: 1rem 1.4rem;
        font-size: 0.9rem;
        color: #7a5c00;
        margin-bottom: 1.5rem;
    }

    /* Linha divisória entre partituras */
    hr {
        border: none;
        border-top: 1px solid #f0f0f0;
        margin: 0.5rem 0;
    }

    /* Remove espaço extra no topo */
    .block-container {
        padding-top: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)


# =============================================================
# CONFIGURAÇÃO DO CAMINHO DA PASTA
# =============================================================
# Altere esta linha para apontar para a pasta de partituras
# no seu computador caso necessário.
PASTA_RAIZ = Path("01 - PARTITURAS")

# Formatos de arquivo aceitos pelo app
FORMATOS_ACEITOS = {".pdf", ".jpg", ".jpeg", ".png"}


# =============================================================
# FUNÇÕES AUXILIARES
# =============================================================

def tamanho_legivel(bytes):
    """Converte tamanho em bytes para formato legível (KB ou MB)."""
    if bytes < 1024:
        return f"{bytes} B"
    elif bytes < 1024 ** 2:
        return f"{bytes / 1024:.1f} KB"
    else:
        return f"{bytes / 1024 ** 2:.1f} MB"


def ordenar_numero(texto):
    """
    Ordena textos numericamente quando possível.
    Exemplo: '2' vem antes de '10' (ao invés de ordem alfabética).
    """
    try:
        return (0, int(texto))
    except:
        return (1, texto.lower())


def ler_arquivo(caminho):
    """Lê e retorna os bytes de um arquivo do disco."""
    with open(caminho, "rb") as f:
        return f.read()


# =============================================================
# FUNÇÃO PRINCIPAL: LEITURA DAS PASTAS
# =============================================================
# O decorator @st.cache_data faz o app guardar o resultado
# na memória, evitando reler todas as pastas a cada clique.
# Para atualizar, o usuário clica em "Recarregar arquivos".
@st.cache_data(show_spinner=False)
def carregar_partituras(pasta_raiz):
    """
    Lê toda a estrutura de pastas e retorna uma lista de dicionários.
    Cada dicionário representa uma partitura com seus dados.

    Estrutura esperada:
        01 - PARTITURAS/
            1 HINOS HARPA/       <- categoria
                01/              <- subpasta
                    arquivo.pdf  <- partitura
    """
    raiz = Path(pasta_raiz)
    lista = []

    # Se a pasta não existir, retorna lista vazia
    if not raiz.exists():
        return lista

    # Percorre cada pasta de categoria (nível 1)
    for pasta_categoria in sorted(raiz.iterdir()):
        if not pasta_categoria.is_dir():
            continue  # ignora arquivos soltos na raiz

        nome_categoria = pasta_categoria.name

        # Arquivos soltos direto na categoria (sem subpasta)
        for arquivo in sorted(pasta_categoria.iterdir()):
            if arquivo.is_file() and arquivo.suffix.lower() in FORMATOS_ACEITOS:
                info = arquivo.stat()
                lista.append({
                    "titulo":    arquivo.stem,       # nome sem extensão
                    "categoria": nome_categoria,
                    "subpasta":  "—",                # sem subpasta
                    "extensao":  arquivo.suffix.lower(),
                    "nome":      arquivo.name,
                    "caminho":   str(arquivo),
                    "tamanho":   info.st_size,
                })

        # Percorre cada subpasta dentro da categoria (nível 2)
        for pasta_sub in sorted(pasta_categoria.iterdir()):
            if not pasta_sub.is_dir():
                continue

            nome_subpasta = pasta_sub.name

            # Percorre todos os arquivos dentro da subpasta
            # rglob("*") pega arquivos em qualquer nível dentro da subpasta
            for arquivo in sorted(pasta_sub.rglob("*")):
                if arquivo.is_file() and arquivo.suffix.lower() in FORMATOS_ACEITOS:
                    info = arquivo.stat()
                    lista.append({
                        "titulo":    arquivo.stem,
                        "categoria": nome_categoria,
                        "subpasta":  nome_subpasta,
                        "extensao":  arquivo.suffix.lower(),
                        "nome":      arquivo.name,
                        "caminho":   str(arquivo),
                        "tamanho":   info.st_size,
                    })

    return lista


# =============================================================
# ESTADO DA SESSÃO
# =============================================================
# O Streamlit recarrega o script a cada interação do usuário.
# O session_state guarda variáveis entre esses recarregamentos,
# funcionando como a "memória" do app enquanto está aberto.
valores_iniciais = {
    "filtro_categoria": "Todas",   # categoria selecionada
    "filtro_subpasta":  "Todas",   # subpasta selecionada
    "busca":            "",        # texto digitado na busca
    "pagina":           "inicio",  # página atual: "inicio" ou "detalhe"
    "partitura_aberta": None,      # dicionário da partitura sendo visualizada
}
for chave, valor in valores_iniciais.items():
    if chave not in st.session_state:
        st.session_state[chave] = valor


# =============================================================
# CARREGA OS DADOS DAS PASTAS
# =============================================================
partituras = carregar_partituras(str(PASTA_RAIZ))

# Lista de categorias únicas, ordenadas numericamente
categorias = sorted(
    {p["categoria"] for p in partituras},
    key=ordenar_numero
)


# =============================================================
# BARRA LATERAL (SIDEBAR)
# =============================================================
with st.sidebar:
    st.markdown("### 🎵 AD Belém")
    st.markdown("**Repositório de Partituras**")
    st.markdown("---")

    # Botão para voltar à tela inicial
    if st.button("🏠  Início", use_container_width=True):
        st.session_state.pagina           = "inicio"
        st.session_state.partitura_aberta = None
        st.session_state.filtro_categoria = "Todas"
        st.session_state.filtro_subpasta  = "Todas"
        st.rerun()  # recarrega a página com os novos valores

    st.markdown("---")
    st.markdown("**📂 Categoria**")

    # Botão "Todas" (sem filtro)
    ativo = st.session_state.filtro_categoria == "Todas"
    if st.button(f"{'✔  ' if ativo else ''}Todas", key="btn_todas", use_container_width=True):
        st.session_state.filtro_categoria = "Todas"
        st.session_state.filtro_subpasta  = "Todas"
        st.session_state.pagina           = "inicio"
        st.rerun()

    # Um botão para cada categoria encontrada nas pastas
    for cat in categorias:
        ativo = st.session_state.filtro_categoria == cat
        if st.button(f"{'✔  ' if ativo else ''}{cat}", key=f"btn_cat_{cat}", use_container_width=True):
            st.session_state.filtro_categoria = cat
            st.session_state.filtro_subpasta  = "Todas"
            st.session_state.pagina           = "inicio"
            st.session_state.partitura_aberta = None
            st.rerun()

    # Mostra subpastas apenas quando uma categoria está selecionada
    if st.session_state.filtro_categoria != "Todas":

        # Pega as subpastas da categoria selecionada
        subpastas = sorted(
            {p["subpasta"] for p in partituras
             if p["categoria"] == st.session_state.filtro_categoria},
            key=ordenar_numero
        )

        if subpastas:
            st.markdown("---")
            st.markdown("**🗂️ Subpasta**")

            # Botão "Todas" para subpastas
            ativo = st.session_state.filtro_subpasta == "Todas"
            if st.button(f"{'✔  ' if ativo else ''}Todas", key="btn_sub_todas", use_container_width=True):
                st.session_state.filtro_subpasta = "Todas"
                st.session_state.pagina          = "inicio"
                st.rerun()

            # Um botão para cada subpasta
            for sub in subpastas:
                ativo = st.session_state.filtro_subpasta == sub
                if st.button(f"{'✔  ' if ativo else ''}{sub}", key=f"btn_sub_{sub}", use_container_width=True):
                    st.session_state.filtro_subpasta = sub
                    st.session_state.pagina          = "inicio"
                    st.rerun()

    st.markdown("---")

    # Botão para reler as pastas (útil quando novos arquivos são adicionados)
    if st.button("🔄  Recarregar arquivos", use_container_width=True):
        st.cache_data.clear()  # limpa o cache para reler as pastas
        st.rerun()

    st.markdown("---")
    st.caption("Extensão Universitária – UNIP 2026")


# =============================================================
# CABEÇALHO PRINCIPAL
# =============================================================
st.markdown("""
<div class="cabecalho">
    <div style="font-size:2.4rem">🎼</div>
    <div>
        <h1>AD Belém – Partituras</h1>
        <p>Repositório digital do Coral da Igreja Assembleia de Deus Belém</p>
    </div>
</div>
""", unsafe_allow_html=True)

# Aviso se a pasta não for encontrada
if not PASTA_RAIZ.exists():
    st.markdown(f"""
    <div class="aviso">
        📂 <strong>Pasta <code>{PASTA_RAIZ}</code> não encontrada.</strong><br><br>
        Coloque o app na mesma pasta que <code>01 - PARTITURAS</code>, ou edite
        a variável <code>PASTA_RAIZ</code> no início do arquivo com o caminho completo.<br>
        Após ajustar, clique em <strong>🔄 Recarregar arquivos</strong> na barra lateral.
    </div>
    """, unsafe_allow_html=True)


# =============================================================
# PÁGINA: INÍCIO
# =============================================================
if st.session_state.pagina == "inicio":

    # --- Cards de estatísticas gerais ---
    total_partituras = len(partituras)
    total_categorias = len(categorias)
    total_pdfs       = sum(1 for p in partituras if p["extensao"] == ".pdf")
    total_imagens    = total_partituras - total_pdfs

    col1, col2, col3, col4 = st.columns(4)
    for coluna, numero, rotulo in zip(
        [col1, col2, col3, col4],
        [total_partituras, total_categorias, total_pdfs, total_imagens],
        ["📄 Partituras", "📂 Categorias", "📕 PDFs", "🖼️ Imagens"]
    ):
        coluna.markdown(
            f'<div class="card-stat">'
            f'<div class="numero">{numero}</div>'
            f'<div class="rotulo">{rotulo}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ==========================================================
    # TELA INICIAL: mostra cards de categoria (sem filtro ativo)
    # ==========================================================
    if st.session_state.filtro_categoria == "Todas" and not st.session_state.busca:

        st.markdown("### Selecione uma categoria")
        st.markdown("<hr>", unsafe_allow_html=True)

        # Exibe os cards em grade de 3 colunas
        colunas = st.columns(3)

        for i, cat in enumerate(categorias):
            # Calcula estatísticas de cada categoria
            qtd_total   = sum(1 for p in partituras if p["categoria"] == cat)
            qtd_subs    = len({p["subpasta"] for p in partituras if p["categoria"] == cat})
            qtd_pdfs    = sum(1 for p in partituras if p["categoria"] == cat and p["extensao"] == ".pdf")
            qtd_imagens = qtd_total - qtd_pdfs

            # Distribui os cards nas colunas (i % 3 garante 3 por linha)
            with colunas[i % 3]:
                st.markdown(f"""
                <div class="card-categoria">
                    <div style="font-size:1.6rem; margin-bottom:0.4rem">🎵</div>
                    <div style="font-weight:700; font-size:0.95rem; color:#1a3a5c; margin-bottom:0.5rem">{cat}</div>
                    <div style="font-size:0.8rem; color:#6b7a8d; line-height:1.8">
                        📄 {qtd_total} partitura(s)<br>
                        📁 {qtd_subs} subpasta(s)<br>
                        📕 {qtd_pdfs} PDF &nbsp;·&nbsp; 🖼️ {qtd_imagens} imagem
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Botão que abre a categoria
                if st.button(f"Abrir", key=f"card_{cat}", use_container_width=True):
                    st.session_state.filtro_categoria = cat
                    st.session_state.filtro_subpasta  = "Todas"
                    st.rerun()

    # ==========================================================
    # TELA DE LISTA: mostra arquivos quando categoria selecionada
    # ==========================================================
    else:

        # Campo de busca por texto
        busca = st.text_input(
            "busca",
            value=st.session_state.busca,
            placeholder="🔍  Buscar por título ou subpasta…",
            label_visibility="collapsed"
        )
        st.session_state.busca = busca

        st.markdown("<hr>", unsafe_allow_html=True)

        # --- Aplica os filtros ---
        resultado = partituras[:]  # cópia da lista completa

        # Filtra por categoria
        if st.session_state.filtro_categoria != "Todas":
            resultado = [p for p in resultado if p["categoria"] == st.session_state.filtro_categoria]

        # Filtra por subpasta
        if st.session_state.filtro_subpasta != "Todas":
            resultado = [p for p in resultado if p["subpasta"] == st.session_state.filtro_subpasta]

        # Filtra por texto digitado na busca
        if busca:
            texto = busca.lower()
            resultado = [p for p in resultado if
                         texto in p["titulo"].lower() or
                         texto in p["categoria"].lower() or
                         texto in p["subpasta"].lower()]

        # Monta descrição do filtro ativo
        filtro_ativo = []
        if st.session_state.filtro_categoria != "Todas":
            filtro_ativo.append(st.session_state.filtro_categoria)
        if st.session_state.filtro_subpasta != "Todas":
            filtro_ativo.append(f"subpasta {st.session_state.filtro_subpasta}")
        descricao = f" — {' / '.join(filtro_ativo)}" if filtro_ativo else ""

        st.markdown(f"**{len(resultado)} partitura(s) encontrada(s){descricao}**")

        if not resultado:
            st.info("Nenhuma partitura encontrada com os filtros selecionados.")

        else:
            # Agrupa as partituras por categoria e subpasta para exibição
            def chave_agrupamento(p):
                return (p["categoria"], p["subpasta"])

            lista_ordenada = sorted(resultado, key=chave_agrupamento)

            for (cat, sub), grupo in groupby(lista_ordenada, key=chave_agrupamento):

                # Cabeçalho do grupo
                st.markdown(
                    f'<span class="etiqueta">{cat}</span> &nbsp;'
                    f'<span class="etiqueta-sub">📁 {sub}</span>',
                    unsafe_allow_html=True
                )

                # Lista cada partitura do grupo
                for p in grupo:
                    icone = "📕" if p["extensao"] == ".pdf" else "🖼️"

                    col_icone, col_info, col_botao = st.columns([0.4, 7, 1.8])

                    with col_icone:
                        st.markdown(
                            f"<div style='font-size:1.3rem; padding-top:6px'>{icone}</div>",
                            unsafe_allow_html=True
                        )

                    with col_info:
                        st.markdown(
                            f'<div class="titulo-partitura">{p["titulo"]}</div>'
                            f'<div class="info-partitura">'
                            f'{p["extensao"].upper().replace(".", "")} &nbsp;·&nbsp; '
                            f'{tamanho_legivel(p["tamanho"])}'
                            f'</div>',
                            unsafe_allow_html=True
                        )

                    with col_botao:
                        if st.button("Abrir", key=f"abrir_{p['caminho']}", use_container_width=True):
                            st.session_state.partitura_aberta = p
                            st.session_state.pagina = "detalhe"
                            st.rerun()

                    st.markdown("<hr>", unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)


# =============================================================
# PÁGINA: VISUALIZAÇÃO DA PARTITURA
# =============================================================
elif st.session_state.pagina == "detalhe":

    p = st.session_state.partitura_aberta

    # Verifica se o arquivo ainda existe no disco
    if p is None or not Path(p["caminho"]).exists():
        st.error("Arquivo não encontrado. Verifique se ainda está na pasta.")
        if st.button("← Voltar"):
            st.session_state.pagina = "inicio"
            st.rerun()
        st.stop()

    # Botão voltar e botão de download lado a lado
    col_voltar, col_download = st.columns([5, 1])

    with col_voltar:
        if st.button("← Voltar"):
            st.session_state.pagina = "inicio"
            st.rerun()

    with col_download:
        # Lê os bytes do arquivo para disponibilizar o download
        bytes_arquivo = ler_arquivo(p["caminho"])
        ext = p["extensao"]

        # Define o tipo MIME correto para cada formato
        if ext == ".pdf":
            mime = "application/pdf"
        else:
            mime = f"image/{ext.replace('.', '').replace('jpg', 'jpeg')}"

        st.download_button(
            label="⬇️ Baixar",
            data=bytes_arquivo,
            file_name=p["nome"],
            mime=mime,
            use_container_width=True
        )

    # Título e informações da partitura
    st.markdown(f"## 🎼 {p['titulo']}")
    st.markdown(
        f'<span class="etiqueta">{p["categoria"]}</span> &nbsp;'
        f'<span class="etiqueta-sub">📁 {p["subpasta"]}</span> &nbsp;'
        f'<span style="font-size:0.82rem; color:#6b7a8d">'
        f'{ext.upper().replace(".", "")} · {tamanho_legivel(p["tamanho"])}'
        f'</span>',
        unsafe_allow_html=True
    )
    st.markdown("---")

    # Exibe o arquivo de acordo com o formato
    if ext in (".jpg", ".jpeg", ".png"):
        # Imagens são exibidas diretamente
        st.image(p["caminho"], use_container_width=True)

    elif ext == ".pdf":
        # PDFs são convertidos para base64 e exibidos em um iframe
        # Base64 é uma forma de transformar arquivos binários em texto
        b64 = base64.b64encode(bytes_arquivo).decode("utf-8")
        st.markdown(
            f'<iframe src="data:application/pdf;base64,{b64}" '
            f'width="100%" height="860px" '
            f'style="border: 1px solid #e8edf2; border-radius: 10px;"></iframe>',
            unsafe_allow_html=True
        )
    else:
        st.warning("Formato não suportado para visualização. Use o botão de download.")
