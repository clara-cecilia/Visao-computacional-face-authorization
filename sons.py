"""Sons do terminal. Para trocar um som, substitua o arquivo .wav em assets/sons."""
from pathlib import Path

try:
    import winsound
except ImportError:  # winsound só existe no Windows
    winsound = None


SONS_ATIVOS = True

PASTA_SONS = Path(__file__).resolve().parent / "assets" / "sons"
SOM_IDENTIFICADO = PASTA_SONS / "identificado.wav"
SOM_NAO_IDENTIFICADO = PASTA_SONS / "nao_identificado.wav"


def tocar_resultado(identificado):
    if not SONS_ATIVOS or winsound is None:
        return
    arquivo = SOM_IDENTIFICADO if identificado else SOM_NAO_IDENTIFICADO
    try:
        winsound.PlaySound(
            str(arquivo),
            winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT,
        )
    except RuntimeError as erro:
        print(f"Não foi possível tocar {arquivo.name}: {erro}")
