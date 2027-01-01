# gitAtas: partes para finalizar

O núcleo já funciona inteiro: `python3 gitatas.py` sobe o painel no
computador, gera QR pessoal por participante (nome, sobrenome, e-mail), o
celular grava e envia pedaços numerados por Wi-Fi, a ata nasce ao vivo e
exporta em texto e Word. A parte de usuário está completa: cadastro,
convite por e-mail, cancelar e regerar QR, pessoas salvas para a próxima
reunião, histórico de reuniões e confirmação da ata pelo participante.
Sem dependências, só Python 3 padrão. O Claude só finaliza as partes
abaixo.

Finalizar em partes reais, uma parte por pedido de fusão, sem quebrar o
núcleo e sem adicionar dependência paga. Publicar os três downloads em
Releases com estes nomes: `gitAtas.exe` (Windows), `gitAtas.apk`
(Android) e o aplicativo iPhone. Os botões de download já estão no
README.

## Parte 1: transcrição local no computador

Transcrever os pedaços de áudio guardados em `gitatas-dados` com modelo
local e grátis (Whisper ou equivalente), em português do Brasil, ligando
cada trecho ao dono da voz e à hora. O reconhecimento do navegador continua
como prévia ao vivo. Sem internet e sem chave paga.

## Parte 2: ata em PDF e envio por e-mail (feita)

PDF e envio por e-mail ja funcionam no nucleo: botao no painel, PDF
anexado, SMTP por variaveis de ambiente GITATAS_SMTP e companhia. Sem
SMTP configurado, o aplicativo diz que nao enviou, sem fingir.

## Fabrica automatica do EXE e do APK

O arquivo `fabrica.yml` na raiz e a fabrica: mover para
`.github/workflows/fabrica.yml` (a integracao da Muse nao tem permissao
de workflow, erro 403 conferido). A partir dai, cada envio para a main
fabrica `gitAtas.exe` no Windows e `gitAtas.apk` no Android e publica os
dois na versao v0.1.0. A fonte do APK ja esta em `android/`.

## Parte 3: aplicativo do celular, Android e iPhone

O gitAtas do celular é aplicativo Android (APK) e iPhone, sem site e sem
página web para o participante. O aplicativo lê o QR pessoal, grava com o gravador do aparelho,
mesmo com a tela apagada, guarda a cópia completa e envia os pedaços
numerados por Wi-Fi para o computador. Botões: gravar, silenciar e "isso
foi decisão". Provar no Android e no iPhone reais.

## Parte 4: testes (feita)

Testes em `testes/test_gitatas.py`, fluxo completo, rodando na fabrica.
Icones: gerar `gitatas.ico` e `android/res/mipmap-xxxhdpi/ic_launcher.png`
a partir do icone do aplicativo (celular como microfone, onda virando
linhas de documento com visto vermelho, fundo escuro); a integracao da
Muse nao sobe arquivo binario.

## Parte 5: EXE do computador

O gitAtas do computador é um EXE Windows, sem site. Dois cliques e abre o
painel: criar reunião, cadastrar participantes, mostrar QR pessoais,
receber os pedaços dos celulares, montar a ata ao vivo e exportar. Sem
instalar Python e sem abrir terminal.
