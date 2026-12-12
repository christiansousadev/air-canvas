# AirCanvas · Quadro branco por gestos

[![Read in English](docs/readme-en.svg)](README.md)

Desenhe um fluxograma com o mouse ou a webcam. O AirCanvas sugere formas geométricas, permite aceitar a sugestão ou manter o traço original e exporta o desenho em três formatos. A reprodução apaga um conector e o recupera antes da exportação.

![Desenho livre convertido em retângulo, conector reto e círculo](docs/demo.gif)

## Executar a reprodução sem câmera

Abra o PowerShell na raiz do repositório com Python 3.12 disponível como `python`. A primeira instalação baixa as dependências. A reprodução usa tempos e coordenadas sintéticas e roda localmente.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m air_canvas demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m air_canvas demo --escala 2 --saida saida
```

## Conferir o fluxograma exportado

A [sequência de entrada](dados/exemplo/fluxo.jsonl) termina com três objetos em ordem. Espere um retângulo azul, uma linha azul e um círculo verde. Compare os tipos, as cores e as espessuras com o [gabarito](dados/esperados/fluxo.json).

![Fluxograma final no quadro com a linha de ligação recuperada](docs/tela.png)

| Arquivo | O que conferir |
|---|---|
| `saida/fluxo.json` | Cada objeto guarda a geometria aceita em `pontos` e o traço bruto em `original`. |
| `saida/fluxo.png` | Na escala padrão `--escala 2`, a imagem mede 2.400 × 1.600 pixels. A escala aceita valores de 1 a 4. |
| `saida/fluxo.pdf` | Uma página com a imagem rasterizada do mesmo desenho. |

## Desenhar com o mouse

~~~powershell
.\.venv\Scripts\python.exe -m air_canvas desenhar --saida saida/meu-quadro
~~~

1. Selecione cor e espessura na paleta. Arraste no quadro e solte para concluir um traço.
2. Se surgir uma sugestão, clique em **Aceitar** para aplicar a forma. Comece outro traço para manter o desenho livre.
3. Escolha **Borracha** e toque no conector. A borracha remove o objeto mais recente cujo traço original esteja a até 12 unidades lógicas. Clique em **Desfazer** para restaurá-lo.
4. Clique em **Exportar**. Uma nova exportação para a mesma pasta substitui os três arquivos de saída. Mude `--saida` para guardar versões.

## Controle opcional por câmera

Instale os pacotes da câmera e baixe uma vez o modelo Hand Landmarker do MediaPipe. O aplicativo lê o arquivo local `modelos/mao.task`. Troque `--camera 0` se o dispositivo desejado usar outro índice.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile 'modelos/mao.task'
.\.venv\Scripts\python.exe -m air_canvas calibrar --camera 0
.\.venv\Scripts\python.exe -m air_canvas desenhar --camera 0
```

Aponte para os quatro cantos na ordem indicada. Em cada canto, espere **10/10** leituras e pressione Espaço. A calibração salva a mão e os limites de movimento em `local/calibracao.json`. Pressione Esc com a janela em foco para sair.

Mantenha o indicador sobre uma ferramenta da paleta por 500 ms. Feche a pinça na área de desenho para iniciar o traço e abra para concluir. Se a mão desaparecer, abra a pinça antes de continuar. **Aceitar**, **Desfazer** e **Exportar** continuam disponíveis na janela.

## Reconhecimento e testes

O [quadro](air_canvas/quadro.py) mantém coordenadas fixas de 1.200 × 800 mesmo com a janela redimensionada. O [reconhecedor com OpenCV](air_canvas/formas.py) aceita linhas de pelo menos 40 unidades com desvio de até quatro. Em contornos fechados, as pontas podem estar a no máximo 12 unidades uma da outra. Essas tolerâncias explicam por que um esboço irregular pode continuar como traço livre.

Os [testes](tests/test_quadro.py) verificam formas, remoção e recuperação de objetos, perda da mão, dimensões da imagem e número de páginas do PDF com dados sintéticos. Use `demo --midia --sem-janela` para gerar novamente as imagens do README. O desempenho com a câmera física depende da luz e do enquadramento.

---

[**Desenvolvedor Christian Sousa**](https://christiansousa.dev)
