# FaceAccess: Sistema de Reconhecimento Facial

Projeto acadêmico da disciplina de Visão Computacional, desenvolvido em Python com OpenCV, Dlib e Face Recognition.

O sistema simula um terminal de controle de acesso: cadastra pessoas pela webcam e, ao reconhecer um rosto cadastrado, exibe a mensagem de acesso liberado e toca um som.

## 1. Funcionalidades

- Cadastro com nome, CPF e fotografia.
- Validação do CPF pelos dígitos verificadores.
- Bloqueio de nomes e CPFs já cadastrados.
- Verificação de que a foto tem exatamente um rosto antes de salvar.
- Reconhecimento facial em tempo real, uma pessoa por vez.
- Interface visual de terminal de acesso, com a pessoa exibida sobre a imagem das catracas.
- Som de acesso liberado e de acesso negado.

## 2. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.12 (64 bits) | Linguagem de programação |
| Face Recognition e Dlib | Detecção e reconhecimento facial |
| OpenCV | Captura e processamento de imagens |
| MediaPipe | Separação entre a pessoa e o fundo |
| CustomTkinter | Interface gráfica |
| Pillow e NumPy | Composição das imagens e operações numéricas |
| winsound | Reprodução dos sons (já incluso no Python para Windows) |

## 3. Estrutura do projeto

```text
Visao-computacional-face-authorization/
├── main.py                  # Reconhecimento facial
├── cadastrar.py             # Cadastro de pessoas
├── abrir_terminal.py        # Janela do terminal
├── design.py                # Interface visual
├── sons.py                  # Sons do resultado
├── instalar.bat             # Instala o ambiente
├── cadastrar.bat            # Abre o cadastro
├── iniciar.bat              # Abre o reconhecimento
├── reconhecimento.bat       # Igual ao iniciar.bat
├── requirements.txt         # Todas as dependências, exceto o Dlib
├── requirements-visual.txt  # Dependências da interface
├── assets/
│   ├── images/              # Imagens da interface
│   └── sons/                # identificado.wav e nao_identificado.wav
├── modelos/                 # Modelo de detecção facial do OpenCV
└── rostos/                  # Fotos e cadastros.json (criados no cadastro)
```

## 4. Pré-requisitos

- Windows 10 ou 11.
- Python 3.12 de 64 bits.
- Git, para clonar o repositório.
- Webcam funcional.
- Arquivo `.whl` do Dlib disponibilizado pelo professor, com `cp312-cp312-win_amd64` no nome.

## 5. Instalação

### 5.1. Obter o projeto

```powershell
git clone https://github.com/clara-cecilia/Visao-computacional-face-authorization.git
cd Visao-computacional-face-authorization
```

Caso tenha recebido o projeto em ZIP, extraia os arquivos e abra a pasta.

### 5.2. Instalação automática (recomendada)

```powershell
.\instalar.bat
```

O instalador cria o ambiente virtual e instala as dependências. Quando solicitado, cole o caminho completo do arquivo `.whl` do Dlib.

### 5.3. Instalação manual

Crie e ative o ambiente virtual:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
```

Instale o Dlib, trocando o caminho pelo do seu arquivo:

```powershell
python -m pip install --upgrade pip
python -m pip install "C:\caminho\do\arquivo-dlib.whl"
```

Instale as demais dependências:

```powershell
python -m pip install -r requirements.txt
```

Verifique a instalação:

```powershell
python -c "import cv2, dlib, face_recognition, customtkinter, mediapipe; print('Ambiente configurado com sucesso!')"
```

## 6. Como usar

### 6.1. Cadastrar uma pessoa

```powershell
.\cadastrar.bat
```

1. Digite o nome, usando apenas letras, espaços, hífen ou apóstrofo.
2. Digite o CPF, somente números.
3. Posicione o rosto diante da câmera.
4. Pressione `ESPAÇO` ou `A` para tirar a foto.

Se a foto não tiver exatamente um rosto, o programa avisa e permite tentar de novo. Para cancelar, pressione `Q` ou feche a janela.

Para excluir um cadastro, apague a foto da pessoa na pasta `rostos/` e o registro dela em `rostos/cadastros.json`.

### 6.2. Iniciar o reconhecimento

```powershell
.\iniciar.bat
```

Posicione o rosto diante da câmera e aguarde cerca de 3 segundos. O terminal mostra um destes resultados:

| Resultado | Mensagem | Som |
|---|---|---|
| Pessoa cadastrada | "Bem-vindo(a), nome!" e "Acesso liberado" | Três notas subindo |
| Pessoa não cadastrada | "Pessoa não reconhecida" e "Acesso negado" | Dois tons graves |

Para encerrar, pressione `Q` ou `ESC`, ou feche a janela.

As fotos são carregadas ao abrir o terminal. Depois de um novo cadastro, feche e abra o reconhecimento.

### 6.3. Personalizar os sons

- **Trocar:** substitua os arquivos em `assets/sons/`, mantendo os nomes e o formato `.wav`.
- **Desligar:** mude `SONS_ATIVOS` para `False` em `sons.py`.

## 7. Funcionamento técnico

1. **Detecção facial:** localiza o rosto na imagem.
2. **Codificação facial:** transforma as características do rosto em uma representação numérica.
3. **Comparação:** calcula a distância entre o rosto capturado e cada rosto cadastrado.
4. **Identificação:** aceita o cadastro mais próximo se a distância for de até `0.50`.

Esse limite não é uma porcentagem de confiança e pode ser ajustado em `main.py`. Valores menores tornam o reconhecimento mais rigoroso.

## 8. Problemas comuns

| Problema | O que fazer |
|---|---|
| "Execute instalar.bat primeiro" | Execute `instalar.bat` antes dos outros programas |
| Erro ao instalar o Dlib | Confirme que o Python é 3.12 de 64 bits e que o `.whl` é compatível |
| "Não foi possível acessar a webcam" | Feche outros programas que estejam usando a câmera |
| "Foto ignorada (esperado um rosto)" | Apague a foto indicada e o registro em `cadastros.json`, se houver, e cadastre a pessoa de novo |
| "cadastros.json está corrompido" | Corrija o conteúdo do arquivo ou restaure uma cópia |

## 9. Privacidade e uso responsável

- As fotografias devem ser obtidas com autorização das pessoas envolvidas.
- Fotos e CPFs ficam armazenados localmente, sem criptografia, na pasta `rostos/`.
- A pasta `rostos/` está no `.gitignore`. Não envie fotos nem CPFs ao repositório.
- O projeto tem finalidade acadêmica e não deve ser usado como único mecanismo de autenticação ou identificação.

---

**Projeto acadêmico de Visão Computacional**
