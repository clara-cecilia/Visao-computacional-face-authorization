"""
"""
import json
import sys
from pathlib import Path

import cv2
import face_recognition


# pasta que salva os rostos
PASTA_ROSTOS = Path(__file__).resolve().parent / "rostos"

# Fica dentro de rostos
ARQUIVO_CADASTROS = PASTA_ROSTOS / "cadastros.json"

JANELA = "Cadastro Facial"


def nome_valido(texto):
    """Aceita letras (com acento), espaço, hífen e apóstrofo. Recusa números e símbolos."""
    if not texto or not any(caractere.isalpha() for caractere in texto):
        return False
    permitidos = " -'"
    return all(caractere.isalpha() or caractere in permitidos for caractere in texto)


def cpf_valido(cpf):
    """Confere o tamanho e os dois dígitos verificadores do CPF."""
    if len(cpf) != 11 or not (cpf.isascii() and cpf.isdigit()):
        return False
    # Sequências como 11111111111 passam na conta, mas não são CPFs válidos.
    if cpf == cpf[0] * 11:
        return False

    for tamanho in (9, 10):
        soma = sum(int(cpf[i]) * (tamanho + 1 - i) for i in range(tamanho))
        digito = soma * 10 % 11 % 10
        if digito != int(cpf[tamanho]):
            return False
    return True


def carregar_cadastros():
    """Lê os cadastros salvos, no formato {cpf: {"nome": ..., "foto": ...}}."""
    if not ARQUIVO_CADASTROS.exists():
        return {}
    return json.loads(ARQUIVO_CADASTROS.read_text(encoding="utf-8"))


def salvar_cadastro(cadastros, nome, cpf, foto):
    """Grava a foto e os dados da pessoa. Se os dados falharem, remove a foto."""
    caminho = PASTA_ROSTOS / f"{nome}.jpg"
    caminho.write_bytes(foto)
    try:
        novos = {**cadastros, cpf: {"nome": nome, "foto": caminho.name}}
        ARQUIVO_CADASTROS.write_text(
            json.dumps(novos, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except OSError:
        caminho.unlink(missing_ok=True)
        raise
    return caminho


def solicitar_nome():
    while True:
        # split/join remove espaços repetidos
        nome = " ".join(input("Digite o nome da pessoa: ").split())

        if not nome_valido(nome):
            print("Nome inválido! Use apenas letras, sem números ou caracteres especiais.")
        elif (PASTA_ROSTOS / f"{nome}.jpg").exists():
            print("Já existe uma pessoa cadastrada com esse nome.")
        else:
            return nome


def solicitar_cpf(cadastros):
    while True:
        cpf = input("Digite o CPF da pessoa (somente números): ").strip()

        if not cpf_valido(cpf):
            print("CPF inválido! Confira os 11 dígitos e digite apenas números.")
        elif cpf in cadastros:
            print("Este CPF já está cadastrado.")
        else:
            return cpf


def contar_rostos(foto):
    #Conta os rostos na foto
    imagem = cv2.imdecode(foto, cv2.IMREAD_COLOR)
    rgb = cv2.cvtColor(imagem, cv2.COLOR_BGR2RGB)
    return len(face_recognition.face_encodings(rgb))


def capturar_foto(camera):
    #Retorna a foto em JPEG (bytes), ou None se o cadastro for cancelado."""
    print("Posicione o rosto na câmera.")
    print("Pressione ESPAÇO para capturar a foto.")
    print("Pressione Q para cancelar.")

    while True:
        sucesso, frame = camera.read()
        if not sucesso:
            print("Erro ao capturar imagem.")
            return None

        cv2.imshow(JANELA, frame)
        tecla = cv2.waitKey(1) & 0xFF

        # Cancelar com Q ou fechando a janela
        fechada = cv2.getWindowProperty(JANELA, cv2.WND_PROP_VISIBLE) < 1
        if tecla in (ord("q"), ord("Q")) or fechada:
            print("Cadastro cancelado.")
            return None

        if tecla not in (ord("a"), ord("A"), ord(" ")):
            continue

        sucesso, foto = cv2.imencode(".jpg", frame)
        if not sucesso:
            print("Não foi possível codificar a foto.")
            continue

        quantidade = contar_rostos(foto)
        if quantidade == 0:
            print("Nenhum rosto encontrado. Ajuste a posição e tente de novo.")
        elif quantidade > 1:
            print("Mais de um rosto na imagem. Deixe apenas uma pessoa e tente de novo.")
        else:
            return foto.tobytes()


def main():
    PASTA_ROSTOS.mkdir(exist_ok=True)

    try:
        cadastros = carregar_cadastros()
    except ValueError:
        print(f"O arquivo {ARQUIVO_CADASTROS} está corrompido. Corrija-o antes de cadastrar.")
        return 1

    nome = solicitar_nome()
    cpf = solicitar_cpf(cadastros)

    camera = cv2.VideoCapture(0)
    try:
        if not camera.isOpened():
            print("Não foi possível acessar a webcam.")
            return 1
        foto = capturar_foto(camera)
    finally:
        camera.release()
        cv2.destroyAllWindows()

    if foto is None:
        return 0

    caminho = salvar_cadastro(cadastros, nome, cpf, foto)
    print(f"Cadastro realizado com sucesso para {nome}!")
    print(f"Foto salva em: {caminho}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
