import argparse
from .quadro import Board
from .visual import save_media
from .calibracao import calibrate, load_profile


def main():
    cli = argparse.ArgumentParser(description="AirCanvas")
    cli.add_argument("modo", choices=["demo", "calibrar", "desenhar"])
    cli.add_argument("--entrada", default="dados/exemplo/fluxo.jsonl")
    cli.add_argument("--camera", type=int)
    cli.add_argument("--escala", type=int, choices=[1, 2, 3, 4], default=2)
    cli.add_argument("--saida", default="saida")
    cli.add_argument("--sem-janela", action="store_true")
    cli.add_argument("--midia", action="store_true")
    a = cli.parse_args()
    path = "local/calibracao.json"
    if a.modo == "demo":
        board = Board(a.entrada, output=a.saida, scale=a.escala)
        if a.midia:
            frames = []
            for t in (0, 1600, 2100, 2650, 3000, 3600, 4900, 5400, 6350, 7025, 7075):
                board.advance(t)
                frames.append(board.render())
            board.advance(float("inf"))
            frames.append(board.render())
            save_media(frames, "docs", -1)
        board.advance(float("inf"))
        board.export()
        if not a.sem_janela:
            from .janela import display

            display("AirCanvas", Board(a.entrada, output=a.saida, scale=a.escala))
        return
    from .janela import display
    from .camera import Camera

    if a.modo == "calibrar":
        calibrate(Camera(a.camera or 0), path)
        return
    profile = load_profile(path) if a.camera is not None else None
    board = Board(profile=profile, output=a.saida, scale=a.escala)
    display("AirCanvas", board, Camera(a.camera, profile["mao"]) if profile else None)


if __name__ == "__main__":
    main()
