# AirCanvas · Gesture-controlled whiteboard

[![Ler em português (PT-BR)](docs/readme-pt-br.svg)](README.pt-BR.md)

Sketch a flowchart with your mouse or a webcam. AirCanvas suggests geometric shapes, lets you accept or keep the original stroke and exports a drawing in three formats. The replay erases a connector and restores it before export.

![A freehand drawing becomes a rectangle, a straight connector and a circle](docs/demo.gif)

## Run the replay without a camera

Open PowerShell in the repository root with Python 3.12 available as `python`. The first installation downloads the dependencies. The replay uses synthetic timestamps and coordinates and runs locally.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m air_canvas demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m air_canvas demo --escala 2 --saida saida
```

## Inspect the exported flowchart

The [input sequence](dados/exemplo/fluxo.jsonl) ends with three objects in order. Expect a blue rectangle, a blue line and a green circle. Compare object types, colors and line widths with the [expected result](dados/esperados/fluxo.json).

![Completed flowchart on the canvas with the restored connecting line](docs/tela.png)

| File | What to look for |
|---|---|
| `saida/fluxo.json` | Each object keeps both the accepted geometry in `pontos` and the raw stroke in `original`. |
| `saida/fluxo.png` | At the default `--escala 2` the image is 2,400 × 1,600 pixels. Supported scales are 1 to 4. |
| `saida/fluxo.pdf` | One page containing a raster image of the same drawing. |

## Draw with the mouse

~~~powershell
.\.venv\Scripts\python.exe -m air_canvas desenhar --saida saida/meu-quadro
~~~

1. Choose a color and width from the palette. Drag across the board and release to finish a stroke.
2. If a shape is suggested, select **Aceitar** to use it. Begin another stroke to keep the freehand drawing instead.
3. Choose **Borracha** and touch the connector. The eraser removes the newest object whose original trace is within 12 logical units. Click **Desfazer** to restore it.
4. Choose **Exportar**. A new export to the same directory replaces its three output files. Use a different `--saida` to keep versions.

## Optional camera control

Install the camera dependencies and download the MediaPipe Hand Landmarker model once. The application reads the local file `modelos/mao.task`. Change `--camera 0` if the desired device has another index.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile 'modelos/mao.task'
.\.venv\Scripts\python.exe -m air_canvas calibrar --camera 0
.\.venv\Scripts\python.exe -m air_canvas desenhar --camera 0
```

Point at the four corners in order. At each corner, wait for **10/10** readings, then press Space. Calibration saves the hand and movement bounds in `local/calibracao.json`. Press Esc with the window focused to exit.

Hover over a palette tool for 500 ms. Pinch on the drawing area to begin a stroke and release to finish. If the hand disappears, open the pinch before continuing. **Aceitar**, **Desfazer** and **Exportar** remain available in the window.

## Recognition and tests

The [board](air_canvas/quadro.py) uses a fixed 1,200 × 800 coordinate system across window sizes. The [OpenCV recognizer](air_canvas/formas.py) accepts lines at least 40 units long with up to four units of deviation. A closed shape requires endpoints at most 12 units apart. These tolerances explain why a loose sketch may remain freehand.

The [tests](tests/test_quadro.py) check shape recognition, erase and undo, hand loss, exported dimensions and PDF page count with synthetic input. Use `demo --midia --sem-janela` to rerender the README images. Live camera performance depends on lighting and framing.

---

[**Developer Christian Sousa**](https://christiansousa.dev)
