# explain-video

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Português**

Transforma um conceito em um **vídeo explicativo narrado**: conversa → roteiro da explicação → slides em HTML → texto da narração →
voz por TTS → legendas → música de fundo → gravação de tela com Playwright → composição com ffmpeg.

Sem humano digital, sem avatar. **Um único HTML é o arquivo-fonte do vídeo inteiro**; imagem e narração derivam dele.

> As instruções e os documentos de referência da skill (`SKILL.md`, `references/`) estão em chinês. O Claude os segue em qualquer idioma que você usar para falar com ele.

## Por que HTML e não PowerPoint ou um editor de vídeo

|  | Ferramentas de arrastar e soltar | Este pipeline |
|---|---|---|
| Mudar uma palavra | Abrir o programa, editar à mão, exportar de novo | Editar um arquivo de texto e rodar o script de novo |
| Fazer o segundo vídeo | Arrastar tudo outra vez | Trocar o arquivo de conteúdo; o template não muda |
| Diff / rollback | Não dá | Dá, é só um monte de arquivos de texto |

O preço é que, na primeira vez, você mesmo escreve o CSS, o que é mais lento do que arrastar slides — mas é um custo único.

## Uso

Depois de instalar (veja o [README da raiz do repositório](../../README.pt-BR.md#instalação)), é só dizer ao Claude Code:

> Faça um vídeo explicativo sobre XXX

Primeiro ela fecha com você o **roteiro da explicação** (uns 8 slides, um `role` por slide). Depois da sua confirmação, gera
o HTML e o texto da narração, e um único comando executa as cinco etapas restantes.

Também dá para refazer só uma parte:

```bash
S=~/.claude/skills/minli-skill/skills/explain-video/scripts

bash $S/build_video.sh presentations/<slug>                       # o fluxo completo
bash $S/build_video.sh presentations/<slug> --tts say             # fazer rodar sem instalar nada
bash $S/build_video.sh presentations/<slug> --only mix,compose --bgm-volume 0.12   # refazer só a mixagem
bash $S/build_video.sh presentations/<slug> --from record         # a imagem mudou: da gravação de tela em diante
```

## Voz: três opções, troque quando quiser

A **voz é a parte mais fácil de substituir no pipeline** — as etapas seguintes só olham a **duração medida** do wav final,
não quem leu. Então comece com o que funciona e melhore depois:

| Engine | O que instalar | Resultado |
|---|---|---|
| `--tts say` | Nada (já vem no macOS) | Voz robótica, serve para validar o fluxo |
| `--tts edge` | `pip install edge-tts` | Vozes neurais gratuitas, dão conta |
| `--tts voicebox` | Rodar o app Voicebox localmente | Clonagem de voz, o mais parecido com você |

O padrão é `--tts auto`: usa o Voicebox se conseguir conectar; senão, edge-tts; senão, `say`.

## Dependências

```bash
pip install playwright pillow && python -m playwright install chromium
brew install ffmpeg
```

Desenvolvido e testado no macOS (Apple Silicon). As partes em Python / ffmpeg são multiplataforma;
só o `--tts say` é exclusivo do macOS.

## Limitações conhecidas (V0)

Com toda a franqueza, esta é uma primeira versão:

1. **A qualidade do HTML varia** — com o mesmo template, uma vez o layout fica bom e na outra um pouco frouxo; as animações são um fade com deslocamento genérico, sem design de verdade.
2. **A narração é monótona** — o TTS não tem variação de entonação; uma voz clonada treinada só com amostras em chinês se entrega
   em palavras em inglês como HTML / TTS / Whisper.
3. **Sem humano digital, sem sincronia labial** — a imagem são slides passando com uma voz em off.

Os três são problemas de engenharia, não de abordagem. As entradas de que o item 3 precisa (uma faixa de voz limpa +
uma linha do tempo frase a frase) este pipeline já produz, então o humano digital é uma **nova etapa acrescentada no final**, não um recomeço.

## Pontos de projeto

- **A duração do áudio é o relógio mestre.** O `data-duration` escrito no roteiro é só uma estimativa; o que vale é quanto o TTS realmente leva.
  A linha do tempo dos slides, as legendas e a duração da gravação são todas escaladas para o `voice.wav` medido, nunca o contrário.
- **Os tempos das legendas são calculados de trás para a frente, a partir do áudio final, e não do roteiro.** A duração estimada pela contagem de caracteres bate nas primeiras frases
  e depois vai se afastando cada vez mais.
- **Não passe o seu próprio roteiro por ASR.** O texto já é conhecido; só falta o **tempo**.
  Distribuir o texto conhecido sobre a duração medida, com peso por caractere, deixa cada frase com erro de cerca de 0,3 s — mais preciso que ASR e sem palavras erradas.

Mais armadilhas estão registradas em "Things that will bite you", no `SKILL.md`.
