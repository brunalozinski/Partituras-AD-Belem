# Repositório de Partituras – AD Belém 🎵

Aplicação web desenvolvida como projeto de **Extensão Universitária** do curso de Ciência da Computação da UNIP – Campus Alphaville, em parceria com o Coral da Igreja Assembleia de Deus Belém.

---

## O que o app faz

- Lê automaticamente uma pasta de partituras no computador
- Exibe as categorias e subpastas organizadas
- Permite buscar partituras por nome
- Visualiza PDFs e imagens direto no navegador
- Permite baixar qualquer arquivo

---

## Pré-requisitos

Você precisa ter o **Python** instalado no computador.

Para verificar se já tem, abra o terminal (Prompt de Comando no Windows) e digite:
```
python --version
```
Se aparecer um número de versão (ex: `Python 3.11.0`), está instalado.

Caso não tenha, baixe em: https://www.python.org/downloads/

---

## Como instalar e rodar

### 1. Baixe os arquivos do projeto

Coloque os arquivos `app_adbelem.py` e `requirements.txt` em uma pasta no seu computador.

### 2. Coloque a pasta de partituras

A pasta `01 - PARTITURAS` deve estar **na mesma pasta** que o arquivo `app_adbelem.py`:

```
📁 minha-pasta/
    📄 app_adbelem.py
    📄 requirements.txt
    📁 01 - PARTITURAS/
        📁 1 HINOS HARPA/
            📁 01/
                📄 arquivo.pdf
        📁 2 HINOS CORAL/
        📁 3 CANTATAS (CADERNOS COMPLETOS)/
        ...
```

> Se a pasta estiver em outro lugar, abra o arquivo `app_adbelem.py` em qualquer editor de texto e altere a linha:
> ```python
> PASTA_RAIZ = Path("01 - PARTITURAS")
> ```
> Exemplo com caminho completo no Windows:
> ```python
> PASTA_RAIZ = Path(r"C:\Users\SeuNome\Documents\01 - PARTITURAS")
> ```

### 3. Abra o terminal na pasta do projeto

**Windows:** Abra a pasta no Explorador de Arquivos, clique na barra de endereço, digite `cmd` e pressione Enter.

### 4. Instale as dependências

```
pip install -r requirements.txt
```

Esse comando instala o Streamlit e as outras bibliotecas necessárias. Só precisa fazer isso uma vez.

### 5. Rode o app

```
streamlit run app_adbelem.py
```

O navegador abrirá automaticamente exemplo: `http://localhost:0000` com o app funcionando.

---

## Como usar

| Ação | Como fazer |
|---|---|
| Ver uma categoria | Clique no card da categoria na tela inicial, ou no nome na barra lateral |
| Filtrar por subpasta | Após selecionar uma categoria, as subpastas aparecem na barra lateral |
| Buscar uma partitura | Digite o nome no campo de busca após selecionar uma categoria |
| Abrir uma partitura | Clique no botão **Abrir** ao lado da partitura |
| Baixar um arquivo | Clique em **⬇️ Baixar** na tela de visualização |
| Adicionar partituras | Coloque o arquivo na subpasta correta e clique em **🔄 Recarregar arquivos** |
| Remover partituras | Delete o arquivo da pasta e clique em **🔄 Recarregar arquivos** |

---

## Formatos de arquivo suportados

| Formato | Visualização | Download |
|---|---|---|
| PDF | ✅ Abre direto no navegador | ✅ |
| JPG / JPEG | ✅ Exibe a imagem | ✅ |
| PNG | ✅ Exibe a imagem | ✅ |

---

## Estrutura do código

```
app_adbelem.py
│
├── Configuração da página         (aparência e título)
├── Estilo visual (CSS)            (cores, fontes, layout)
├── Configuração da pasta raiz     (onde ficam os arquivos)
├── Funções auxiliares             (tamanho, ordenação, leitura)
├── Função carregar_partituras()   (lê toda a estrutura de pastas)
├── Estado da sessão               (memória do app entre cliques)
├── Barra lateral                  (filtros de categoria e subpasta)
├── Cabeçalho                      (título azul no topo)
├── Página: Início                 (cards de categoria ou lista de arquivos)
└── Página: Detalhe                (visualização e download do arquivo)
```

---

## Tecnologias utilizadas

| Tecnologia | Uso |
|---|---|
| Python 3.x | Linguagem de programação |
| Streamlit | Framework para criar a interface web |
| pathlib | Leitura de pastas e arquivos |
| base64 | Exibição de PDFs no navegador |

---

## Desenvolvido por

**Beatriz Santos Sousa**
**Bruna Lozinski**
**Haniel Ribeiro**
**Yasmin Sampaio**
Ciência da Computação – UNIP Campus Alphaville  
Extensão Universitária – 2026

Em parceria com o **Coral da Igreja Assembleia de Deus Belém (AD Belém)**.
