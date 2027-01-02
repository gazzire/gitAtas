![gitAtas](capa-gitatas-grande.gif)

# gitAtas

<a href="README.pt-BR.md"><img src="https://img.shields.io/badge/Ler%20em-Portugu%C3%AAs-2ea44f?style=for-the-badge" alt="Ler em Português"></a>

## [⬇ DOWNLOAD Windows (gitAtas.exe)](https://github.com/gazzire/gitAtas/releases/latest/download/gitAtas.exe)

## [⬇ DOWNLOAD Android (gitAtas.apk)](https://github.com/gazzire/gitAtas/releases/latest/download/gitAtas.apk)

Windows: run `gitAtas.exe`, then open http://localhost:8765. Android:
install `gitAtas.apk`, open it and paste your personal meeting link, or
just open your personal QR in the browser. iPhone: by the QR, no app yet.
[Source code (zip)](https://github.com/gazzire/gitAtas/archive/refs/heads/main.zip)

**Every phone is a microphone. The computer is the minutes.**

gitAtas is a meeting minutes app where each participant uses their own phone
as a microphone and the computer builds the minutes live: who said what,
decisions, tasks, owners and deadlines.

## The idea

- One app on the computer, one on the phone.
- Each participant gets a personal QR code tied to their first name, surname
  and email.
- The phone records with its own recorder, even with the screen off, and keeps
  the full copy of the recording.
- Only data travels over the network: numbered audio chunks sent over Wi-Fi to
  the computer.
- The computer confirms each chunk, transcribes locally and builds the minutes
  during the meeting.
- If the connection drops, the phone keeps recording and sends the rest when
  the network returns. Nothing is lost, nothing is duplicated.
- Who said what comes from each person's own device, identified by their QR.
- During the meeting, what each participant says appears large on the computer
  screen, like a teleprompter, with a full screen button for a TV or projector.
- At the end, the minutes come out as PDF and Word and go by email to the
  participants, with each person's tasks.

Works for in-person, remote and mixed meetings, with a single set of minutes.

## How it works

1. On the computer, the organizer creates the meeting and registers each
   participant with first name, surname and email.
2. The app creates a different QR code for each person and sends the invitation
   by email.
3. Each participant scans their own QR with the phone and joins already
   identified.
4. Before recording, the app registers the notice to the participants.
5. Press the big button and the phone records without stopping, sending
   numbered chunks over Wi-Fi. On the same network, straight to the computer.
   From outside, over the internet.
6. The computer transcribes each chunk and the minutes are born live: speech
   with name and time, decision, task with owner and deadline, open point. Each
   item is linked to the part of the recording that proves it.
7. Buttons on the phone: mute and "that was a decision".
8. Ending on any device closes the minutes, creates PDF and Word and sends them
   by email.

## Principles

- Free and local: transcription on your own computer, no cloud required.
- No bot in the call and no room microphone to buy.
- Audio and minutes stay with the user, with word search.
- A personal QR is valid only for that meeting and can be cancelled and
  created again.
- Brazilian Portuguese as the main language, with English.

## Product shape

No website. gitAtas is an **EXE on the computer** and an **app on the phone,
Android and iPhone**.

## Running the current core

Needs only Python 3, nothing to install:

```
python3 gitatas.py
```

If port 8765 is already in use: `python3 gitatas.py --port 8777`.

Open `http://localhost:8765` on the computer, create the meeting, register the
participants and show each one their personal QR. Even when you open it through
`localhost`, the QR carries the computer's network address, which the phone can
reach.

For the phone microphone to work on the Wi-Fi network, run it with https:

```
python3 gitatas.py --https
```

The certificate is self-signed, created on the first run. The phone shows a
security warning the first time: continue past it. Data stays in the
`gitatas-dados` folder, next to the program, also with the `.exe`.

The panel, history, contacts, exports and audio open only on the computer
itself. Over the network, the phone reaches only the recorder of its own QR.

Live transcription uses the speech recognition of the phone's browser, when it
offers one. The audio chunks are always recorded and kept on the computer, with
or without transcription. If the phone reloads the page, the new recording is
kept separately, without erasing the earlier one. A sentence with "fica
decidido" becomes a decision in the minutes and a sentence with "eu faço"
becomes a task for whoever said it. Items can also be added by hand on the
panel. The minutes export as text and Word.
