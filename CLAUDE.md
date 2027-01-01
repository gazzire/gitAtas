# gitAtas: partes para finalizar

O núcleo já funciona: `python3 gitatas.py` sobe o painel no computador,
gera QR pessoal por participante (nome, sobrenome, e-mail), o celular grava
e envia pedaços numerados por Wi-Fi, a ata nasce ao vivo e exporta em texto
e Word. Sem dependências, só Python 3 padrão.

Finalizar em partes reais, uma parte por pedido de fusão, sem quebrar o
núcleo e sem adicionar dependência paga:

## Parte 1: transcrição local no computador

Transcrever os pedaços de áudio guardados em `gitatas-dados` com modelo
local e grátis (Whisper ou equivalente), em português do Brasil, ligando
cada trecho ao dono da voz e à hora. O reconhecimento do navegador continua
como prévia ao vivo. Sem internet e sem chave paga.

## Parte 2: ata em PDF e envio por e-mail

Exportar a ata em PDF formatado e enviar ata e tarefas para o e-mail de
cada participante, com configuração simples do remetente. Nada é enviado
sem o organizador apertar o botão de enviar.

## Parte 3: aplicativo instalável no celular

Transformar a página do gravador em aplicativo instalável na tela inicial,
com ícone e nome gitAtas, e provar gravação com a tela apagada no Android.
Se o navegador pausar, documentar o limite e a saída no README.

## Parte 4: testes

Testes automatizados do núcleo: criar reunião, QR pessoal, envio de pedaço
numerado, decisão e tarefa automáticas pela fala, exportação da ata.
Rodar em integração contínua a cada pedido de fusão.

## Parte 5: página pública

Página de apresentação em português e inglês, botão grande de entrada,
publicada no GitHub Pages, contando a ideia: cada celular um microfone, o
computador a ata.
