from pypdf import PdfReader
from PIL import Image
from air_canvas.quadro import Board
from air_canvas.arquivos import read_json
from air_canvas.formas import recognize


def test_export(tmp_path):
    app = Board("dados/exemplo/fluxo.jsonl", output=tmp_path)
    app.advance(float("inf"))
    app.export()
    expected = read_json("dados/esperados/fluxo.json")
    assert [{k: i[k] for k in expected[0]} for i in app.objects] == expected
    assert Image.open(tmp_path / "fluxo.png").size == (2400, 1600)
    assert len(PdfReader(tmp_path / "fluxo.pdf").pages) == 1


def test_erase_and_undo():
    app = Board()
    app.pointer(100, 200, "press")
    app.pointer(500, 200, "move")
    app.pointer(500, 200, "release")
    app.choose("aceitar")
    app.erase((400, 48))
    assert not app.objects
    app.choose("desfazer")
    assert app.objects[0]["tipo"] == "linha"


def test_perda():
    app = Board()
    app.observe(100, dict(gesto="pinca", x=0.1, y=0.1))
    app.observe(200, dict(gesto="ausente"))
    app.observe(300, dict(gesto="pinca", x=0.9, y=0.9))
    assert not app.trace and len(app.objects) == 1
    assert recognize([(0, 0), (130, 2), (260, 0)])[0] == "linha"
    assert recognize([(0, 0), (20, 40), (30, 5)]) is None
