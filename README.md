# AirCanvas · Quadro branco no ar

O quadro converte um contorno em retângulo, reconhece um círculo e guarda cada objeto com a trilha original. A demonstração apaga e recupera um conector antes de exportar o fluxograma.

![Demonstração sintética](docs/demo.gif)

## Rodar a demonstração

Com Python 3.12 e PowerShell, abra esta pasta. A demonstração funciona com os dados sintéticos versionados e dispensa webcam. O preparo inicial baixa dependências.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m air_canvas demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m air_canvas demo --escala 2 --saida saida
```

Confira em `saida/` os arquivos fluxo.json, fluxo.png e fluxo.pdf. A imagem em escala 2 mede 2400 × 1600 pixels. O PDF tem uma página. Para recriar as mídias deste README, acrescente `--midia --sem-janela` ao comando.

## Desenho livre

Abra `python -m air_canvas desenhar` usando o Python do ambiente virtual. Clique na paleta e arraste o mouse no quadro. Para transformar um traço, use **Aceitar** quando a forma sugerida aparecer. Se começar outro desenho, o traço livre será preservado. A borracha remove o objeto mais recente a até 12 unidades do ponteiro. **Desfazer** reverte a última ação. **Exportar** grava os arquivos da sessão.

O módulo `air_canvas/quadro.py` mantém as coordenadas lógicas de 1200 × 800, inclusive quando a janela muda de tamanho. Em `formas.py`, linhas admitem desvio de 4 unidades e contornos fechados usam tolerância de 12 unidades entre pontas. Os desenhos aceitos mantêm os pontos brutos em `original`.

## Câmera opcional

Instale as dependências adicionais e guarde o modelo oficial do MediaPipe em `modelos/mao.task` dentro da pasta do projeto. Os comandos abaixo fazem o download uma vez. A captura e a interpretação ocorrem no computador.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile 'modelos/mao.task'
.\.venv\Scripts\python.exe -m air_canvas calibrar --camera 0
.\.venv\Scripts\python.exe -m air_canvas desenhar --camera 0
```

Calibre os quatro cantos com Espaço. Mova o indicador no topo para escolher uma ferramenta e mantenha por meio segundo. Feche a pinça no quadro para começar um traço e abra para terminar. Após perda da mão, abra a pinça antes de retomar. Os botões de aceitar, desfazer e exportar continuam acessíveis pela janela. Pressione Esc com a janela em foco para encerrar.

## Verificação e limites

Os testes usam o relógio da sequência sintética. Os resultados de referência são determinísticos. Luz, enquadramento e resolução da câmera afetam o uso ao vivo. A validação automatizada cobre os dados simulados e preserva o controle do computador. A sessão com câmera e os atalhos reais precisam ser conferidos no equipamento de destino.

[Captura da interface](docs/tela.png) · [Exemplos de entrada](dados/exemplo) · [Resultados esperados](dados/esperados)
