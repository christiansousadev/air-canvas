from copy import deepcopy
from math import dist
from pathlib import Path
from PIL import Image, ImageDraw
from .formas import recognize, distance
from .replay import Timeline
from .calibracao import map_point
from .arquivos import save_json
from .visual import frame, box, text, cursor, WHITE, MINT, TEAL, INK, LINE, MUTED

COLORS = {"azul": "#1759C4", "verde": "#16815D", "coral": "#C84436"}
NAMES = {
    "retangulo": "Retângulo",
    "circulo": "Círculo",
    "livre": "Livre",
    "linha": "Linha",
}
TOOLS = [*COLORS, "2", "6", "12", "borracha", "aceitar", "desfazer"]


class Board(Timeline):
    def __init__(self, source=None, profile=None, output="saida", scale=2):
        self.profile = profile
        self.output = Path(output)
        self.scale = scale
        super().__init__(source)

    def reset(self):
        self.objects = []
        self.history = []
        self.pen, self.width = "azul", 6
        self.active = self.lost = self.eraser = False
        self.trace = []
        self.suggestion = self.tip = self.hold = None
        self.index = self.clock = 0

    def choose(self, tool):
        if tool in COLORS:
            self.pen, self.eraser = tool, False
        elif tool in ("2", "6", "12"):
            self.width = int(tool)
        elif tool == "borracha":
            self.eraser = True
        elif tool == "aceitar" and self.suggestion and self.objects:
            self.history.append(deepcopy(self.objects))
            item = self.objects[-1]
            item["tipo"], item["pontos"] = self.suggestion
            self.suggestion = None
        elif tool == "desfazer" and self.history:
            self.objects = self.history.pop()
            self.suggestion = None

    def erase(self, point):
        for item in reversed(self.objects):
            raw = item["original"]
            if dist(point, raw[0]) <= 12 or any(
                distance(point, a, b) <= 12 for a, b in zip(raw, raw[1:])
            ):
                self.history.append(deepcopy(self.objects))
                self.objects.remove(item)
                break

    def finish(self):
        self.active = False
        if self.trace:
            self.history.append(deepcopy(self.objects))
            self.index += 1
            self.objects.append(
                dict(
                    id=self.index,
                    tipo="livre",
                    pontos=self.trace,
                    original=self.trace,
                    cor=COLORS[self.pen],
                    largura=self.width,
                )
            )
            self.suggestion = recognize(self.trace)
            self.trace = []

    def observe(self, t, obs):
        self.clock = t
        if "acao" in obs:
            self.choose(obs["acao"])
            return
        if self.profile:
            obs = map_point(obs, self.profile)
            if obs.get("presente"):
                if obs["y"] < 0.13:
                    obs.update(
                        zona="paleta",
                        ferramenta=TOOLS[
                            min(len(TOOLS) - 1, int(obs["x"] * len(TOOLS)))
                        ],
                    )
                else:
                    obs.update(zona="quadro", y=(obs["y"] - 0.13) / 0.87)
        gesture = obs.get("gesto", obs.get("pose"))
        if gesture == "ausente":
            self.finish()
            self.hold = self.tip = None
            self.lost = True
            return
        if self.lost:
            if gesture != "pinca":
                self.lost = False
            return
        if obs.get("zona") == "paleta":
            self.finish()
            tool = obs["ferramenta"]
            if not self.hold or tool != self.hold[0]:
                self.hold = (tool, t)
            if self.hold[1] is not None and t - self.hold[1] >= 500:
                self.choose(tool)
                self.hold = (tool, None)
            return
        self.hold = None
        pos = round(1200 * obs["x"]), round(800 * obs["y"])
        self.tip = pos
        if gesture != "pinca":
            self.finish()
            return
        if not self.active:
            self.suggestion = None
            self.active = True
            if self.eraser:
                self.erase(pos)
        if not self.eraser and (not self.trace or pos != self.trace[-1]):
            self.trace.append(pos)

    def pointer(self, x, y, kind):
        if kind == "press" and 95 <= y <= 155 and 25 <= x < 1096:
            self.choose(TOOLS[(x - 25) // 119])
            return
        if kind == "release":
            self.finish()
        elif 40 <= x <= 790 and 170 <= y <= 670:
            self.observe(
                self.clock, dict(gesto="pinca", x=(x - 40) / 750, y=(y - 170) / 500)
            )

    def sheet(self, scale):
        img = Image.new("RGB", (round(1200 * scale), round(800 * scale)), WHITE)
        d = ImageDraw.Draw(img)
        elements = self.objects.copy()
        if self.trace:
            elements.append(
                dict(
                    tipo="livre",
                    pontos=self.trace,
                    largura=self.width,
                    cor=COLORS[self.pen],
                )
            )
        for item in elements:
            points = [(x * scale, y * scale) for x, y in item["pontos"]]
            width = max(1, round(item["largura"] * scale))
            if item["tipo"] == "circulo":
                d.ellipse(points, outline=item["cor"], width=width)
            elif len(points) == 1:
                x, y = points[0]
                r = width / 2
                d.ellipse((x - r, y - r, x + r, y + r), fill=item["cor"])
            else:
                d.line(points, fill=item["cor"], width=width, joint="curve")
        return img

    def export(self):
        self.finish()
        self.output.mkdir(parents=True, exist_ok=True)
        img = self.sheet(self.scale)
        img.save(self.output / "fluxo.png")
        img.save(self.output / "fluxo.pdf", resolution=100 * self.scale)
        save_json(self.output / "fluxo.json", self.objects)
        print("Exportado em", self.output)

    def clear(self):
        from PySide6.QtWidgets import QMessageBox

        if (
            QMessageBox.question(None, "Limpar", "Limpar todo o quadro?")
            == QMessageBox.Yes
        ):
            self.history.append(deepcopy(self.objects))
            self.suggestion = None
            self.objects.clear()

    def controls(self):
        return [
            ("Aceitar", lambda: self.choose("aceitar")),
            ("Desfazer", lambda: self.choose("desfazer")),
            ("Limpar", self.clear),
            ("Exportar", self.export),
        ]

    def hint(self):
        return "Indicador: apontar   •   Pinça: desenhar   •   Mantenha o ponteiro sobre a paleta por 0,5 s"

    def render(self):
        img, d = frame(
            "AirCanvas",
            "Quadro de desenho",
            "Borracha" if self.eraser else f"Pincel   /   {self.width} px",
        )
        for i, name in enumerate(TOOLS):
            x = 25 + 119 * i
            active = (
                (name == self.pen and not self.eraser)
                or name == str(self.width)
                or (name == "borracha" and self.eraser)
            )
            box(
                d,
                (x, 95, x + 109, 151),
                MINT if active else WHITE,
                12,
                TEAL if self.hold and name == self.hold[0] else None,
            )
            text(d, x + 55, 123, name.title(), 17, COLORS.get(name, INK), True, "mm")
        img.paste(self.sheet(0.625), (40, 170))
        box(d, (812, 170, 1090, 670), WHITE, edge=LINE)
        text(d, 840, 205, "Objetos", 23, INK, True)
        for i, item in enumerate(self.objects[-6:]):
            y = 264 + i * 46
            d.ellipse((840, y, 858, y + 18), fill=item["cor"])
            text(d, 875, y, NAMES[item["tipo"]], 18, INK)
        if self.suggestion:
            text(d, 840, 580, "Sugestão", 17, MUTED)
            text(d, 840, 612, NAMES[self.suggestion[0]], 23, TEAL, True)
        if self.tip and not self.hold:
            cursor(d, 40 + self.tip[0] * 0.625, 170 + self.tip[1] * 0.625, self.active)
        return img
