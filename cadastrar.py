from contextlib import closing
from pathlib import Path
import re
import sqlite3

import cv2
import mediapipe as mp


BASE = Path(__file__).resolve().parent
PASTA_ROSTOS = BASE / "rostos"
BANCO = BASE / "cadastros.sqlite3"
FORMATO_CPF = r"(?:[0-9]{11}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2})"


def digito_verificador(digitos):
    pesos = range(len(digitos) + 1, 1, -1)
    soma = sum(int(digito) * peso for digito, peso in zip(digitos, pesos))
    return str((soma * 10) % 11 % 10)


def normalizar_cpf(entrada):
    if not entrada.strip():
        raise ValueError("O CPF é obrigatório.")
    if not re.fullmatch(FORMATO_CPF, entrada):
        raise ValueError("CPF inválido. Use 11 dígitos ou o formato XXX.XXX.XXX-XX.")

    cpf = entrada.replace(".", "").replace("-", "")
    if (len(set(cpf)) == 1
            or digito_verificador(cpf[:9]) != cpf[9]
            or digito_verificador(cpf[:10]) != cpf[10]):
        raise ValueError("CPF inválido. Confira os dígitos informados.")
    return cpf


def caminho_foto(nome):
    return PASTA_ROSTOS / (nome + ".jpg")


def cpf_cadastrado(banco, cpf):
    consulta = banco.execute("SELECT nome FROM pessoas WHERE cpf = ?", (cpf,))
    pessoa = consulta.fetchone()
    return pessoa is not None and caminho_foto(pessoa[0]).exists()


def solicitar_cpf(banco):
    while True:
        try:
            cpf = normalizar_cpf(input("Digite o CPF da pessoa: "))
        except ValueError as erro:
            print(erro)
            continue

        if not cpf_cadastrado(banco, cpf):
            return cpf
        print("CPF já cadastrado. Digite outro CPF.")


def validar_rosto(frame, detector_rostos, detector_maos):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    rostos = detector_rostos.process(rgb).detections or []
    if len(rostos) != 1:
        return "Posicione apenas um rosto de frente para a câmera."

    rosto = rostos[0].location_data.relative_bounding_box
    esquerda, topo = rosto.xmin, rosto.ymin
    direita = esquerda + rosto.width
    base = topo + rosto.height
    if esquerda < 0 or topo < 0 or direita > 1 or base > 1:
        return "Mantenha o rosto inteiro dentro da imagem."

    maos = detector_maos.process(rgb).multi_hand_landmarks or []
    for mao in maos:
        xs = [ponto.x for ponto in mao.landmark]
        ys = [ponto.y for ponto in mao.landmark]
        if min(xs) < direita and max(xs) > esquerda and min(ys) < base and max(ys) > topo:
            return "Afaste a mão do rosto e tente novamente."
    return None


def capturar_foto():
    camera = cv2.VideoCapture(0)
    try:
        if not camera.isOpened():
            print("Não foi possível acessar a webcam.")
            return None

        print("Posicione o rosto na câmera.")
        print("Pressione ESPAÇO para capturar a foto ou Q para cancelar.")
        with (
            mp.solutions.face_detection.FaceDetection() as detector_rostos,
            mp.solutions.hands.Hands(static_image_mode=True) as detector_maos,
        ):
            while True:
                sucesso, frame = camera.read()
                if not sucesso:
                    print("Erro ao capturar imagem.")
                    return None

                cv2.imshow("Cadastro Facial", frame)
                tecla = cv2.waitKey(1) & 0xFF
                if tecla in (ord("a"), ord(" ")):
                    erro = validar_rosto(frame, detector_rostos, detector_maos)
                    if erro:
                        print(erro)
                        continue
                    sucesso, dados = cv2.imencode(".jpg", frame)
                    if sucesso:
                        return dados.tobytes()
                    print("Não foi possível codificar a foto.")
                    return None

                if tecla in (ord("q"), ord("Q")) or cv2.getWindowProperty(
                    "Cadastro Facial", cv2.WND_PROP_VISIBLE
                ) < 1:
                    print("Cadastro cancelado.")
                    return None
    except cv2.error:
        print("Erro ao capturar imagem.")
        return None
    finally:
        camera.release()
        cv2.destroyAllWindows()


def salvar_cadastro(banco, nome, cpf, foto, caminho):
    foto_criada = False
    try:
        with banco:
            # Adquire o bloqueio de escrita antes de conferir a foto anterior.
            banco.execute("BEGIN IMMEDIATE")
            if not cpf_cadastrado(banco, cpf):
                # A exclusão da foto deixa o registro antigo no SQLite.
                # Substitui esse registro apenas se o novo cadastro for salvo.
                banco.execute("DELETE FROM pessoas WHERE cpf = ?", (cpf,))
            banco.execute(
                "INSERT INTO pessoas (cpf, nome, foto) VALUES (?, ?, ?)",
                (cpf, nome, foto),
            )
            with caminho.open("xb") as arquivo:
                foto_criada = True
                arquivo.write(foto)
    except BaseException:
        # Se a gravação falhar, a transação é revertida e a foto é removida.
        if foto_criada:
            caminho.unlink()
        raise


def cadastrar(banco, nome, caminho):
    banco.execute("""
        CREATE TABLE IF NOT EXISTS pessoas (
            cpf TEXT PRIMARY KEY NOT NULL,
            nome TEXT NOT NULL,
            foto BLOB NOT NULL
        )
    """)
    cpf = solicitar_cpf(banco)
    foto = capturar_foto()
    if foto is None:
        return

    PASTA_ROSTOS.mkdir(exist_ok=True)
    while True:
        try:
            salvar_cadastro(banco, nome, cpf, foto, caminho)
        except sqlite3.IntegrityError:
            if not cpf_cadastrado(banco, cpf):
                raise
            print("CPF já cadastrado. Digite outro CPF.")
            cpf = solicitar_cpf(banco)
        except FileExistsError:
            print("Já existe uma pessoa cadastrada com esse nome.")
            return
        else:
            print("Cadastro salvo.")
            return


def main():
    nome = input("Digite o nome da pessoa: ").strip()
    if not nome:
        print("O nome é obrigatório.")
        return
    if any(caractere in nome for caractere in '<>:"/\\|?*'):
        print("Nome inválido para o arquivo da foto.")
        return

    caminho = caminho_foto(nome)
    if caminho.exists():
        print("Já existe uma pessoa cadastrada com esse nome.")
        return

    try:
        with closing(sqlite3.connect(BANCO)) as banco:
            cadastrar(banco, nome, caminho)
    except (sqlite3.Error, OSError):
        print("Não foi possível salvar o cadastro. Verifique o banco e a pasta de fotos.")
    except (EOFError, KeyboardInterrupt):
        print("\nCadastro cancelado.")


if __name__ == "__main__":
    main()
