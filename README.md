# gitAtas

## [⬇ DOWNLOAD Windows (gitAtas.exe)](https://github.com/gazzire/gitAtas/releases/latest/download/gitAtas.exe)

## [⬇ DOWNLOAD Android (gitAtas.apk)](https://github.com/gazzire/gitAtas/releases/latest/download/gitAtas.apk)

Windows: run `gitAtas.exe`, then open http://localhost:8765. Android:
install `gitAtas.apk`, open it and paste your personal meeting link, or
just open your personal QR in the browser. iPhone: by the QR, no app yet.
[Source code (zip)](https://github.com/gazzire/gitAtas/archive/refs/heads/main.zip)

**Cada celular é um microfone. O computador é a ata.**

gitAtas é um aplicativo de atas de reunião em que cada participante usa o
próprio celular como microfone e o computador monta a ata ao vivo, com quem
falou o quê, decisões, tarefas, responsáveis e prazos.

## A ideia

- Um aplicativo no computador e outro no celular.
- Cada participante tem um código QR pessoal, ligado ao nome, sobrenome e
  e-mail cadastrados.
- O celular grava com o gravador do próprio aparelho, mesmo com a tela
  apagada, e guarda a cópia completa da gravação.
- Pela rede vão só os dados: pedaços numerados do áudio, enviados por Wi-Fi
  para o computador.
- O computador confirma cada pedaço, transcreve localmente e monta a ata
  durante a reunião.
- Se a conexão cair, o celular continua gravando e envia o que faltou quando
  a rede voltar. Nada se perde e nada duplica.
- Quem falou o quê vem do aparelho de cada pessoa, já identificado pelo QR
  pessoal.
- Durante a reunião, a fala de cada participante aparece grande na tela do
  computador, como um teleprompter, com botão de tela cheia para TV ou
  projetor.
- Ao terminar, a ata sai em PDF e Word e vai para o e-mail dos
  participantes, junto com as tarefas de cada um.

Funciona em reunião presencial, remota ou mista, com uma ata só.

## Como funciona

1. No computador, o organizador cria a reunião e cadastra cada participante
   com nome, sobrenome e e-mail.
2. O aplicativo gera um código QR diferente para cada pessoa e envia o
   convite por e-mail.
3. Cada participante lê o próprio QR com o celular e entra já identificado.
4. Antes de gravar, o aplicativo registra o aviso aos participantes.
5. Apertou o botão grande, o celular grava sem parar e envia em pedaços
   numerados por Wi-Fi. Na mesma rede, direto para o computador. De fora,
   pela internet.
6. O computador transcreve cada pedaço e a ata nasce ao vivo: fala com nome
   e hora, decisão, tarefa com responsável e prazo, ponto em aberto. Cada
   item ligado ao trecho da gravação que prova.
7. Botões no celular: silenciar e "isso foi decisão".
8. Encerrar em qualquer aparelho fecha a ata, gera PDF e Word e envia por
   e-mail.

## Princípios

- Grátis e local: transcrição no próprio computador, sem nuvem obrigatória.
- Sem robô na chamada e sem microfone de sala para comprar.
- Áudio e ata guardados com o usuário, com busca por palavra.
- QR pessoal vale só para aquela reunião e pode ser cancelado e regerado.
- Português do Brasil como língua principal, com inglês.

## Forma do produto

Sem site. O gitAtas é um **EXE no computador** e um **aplicativo no celular, Android e iPhone**.

## Como rodar o núcleo atual

Requer só Python 3, sem instalar nada:

```
python3 gitatas.py
```

Se a porta 8765 já estiver em uso: `python3 gitatas.py --port 8777`.

Abra `http://localhost:8765` no computador, crie a reunião, cadastre os
participantes e mostre o QR pessoal de cada um. Mesmo abrindo por `localhost`,
o QR leva o endereço do computador na rede, que o celular alcança.

Para o microfone do celular funcionar na rede Wi-Fi, rode com https:

```
python3 gitatas.py --https
```

O certificado é próprio, gerado na primeira vez. O celular mostra um aviso
de segurança na primeira entrada: avance para continuar. Os dados ficam na
pasta `gitatas-dados`, ao lado do programa, também no `.exe`.

O painel, o histórico, os contatos, as exportações e o áudio só abrem no
próprio computador. Pela rede, o celular alcança apenas o gravador do seu QR.

A transcrição ao vivo usa o reconhecimento de voz do navegador do celular,
quando ele oferece. O áudio em pedaços é sempre gravado e guardado no
computador, com ou sem transcrição. Se o celular recarregar a página, a nova
gravação é guardada à parte, sem apagar a anterior. Frase com "fica decidido" vira decisão
na ata e frase com "eu faço" vira tarefa do dono da voz. Itens também podem
ser adicionados à mão no painel. A ata exporta em texto e Word.

---

# gitAtas (English)

**Every phone is a microphone. The computer is the minutes.**

gitAtas is a meeting minutes app where each participant uses their own phone
as a microphone and the computer builds the minutes live: who said what,
decisions, tasks, owners and deadlines.

- One app on the computer, one on the phone.
- Each participant gets a personal QR code tied to their first name, surname
  and email.
- The phone records with its own recorder, screen off, keeping the full copy.
- Only data travels: numbered audio chunks sent over Wi-Fi to the computer.
- The computer confirms each chunk, transcribes locally and builds the
  minutes during the meeting.
- If the connection drops, the phone keeps recording and sends the rest when
  the network returns. Nothing is lost, nothing is duplicated.
- Who said what comes from each person's own device, identified by their QR.
- At the end, minutes export to PDF and Word and go by email to every
  participant, with each person's tasks.

Works for in-person, remote and mixed meetings, with a single set of minutes.
Free and local, no bot in the call, no room microphone to buy.
