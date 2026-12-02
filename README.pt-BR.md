# yoosee-local

**Objetivo: fazer uma câmera Wi-Fi barata Yoosee / Gwell funcionar 100% na rede local, sem a nuvem do fabricante.**

🇺🇸 [Read in English](README.md)

## Situação

| | |
|---|---|
| ✅ Vídeo local (RTSP → go2rtc no Raspberry Pi, assistindo no navegador) | funciona |
| ✅ Câmera saindo pela rede do Raspberry, com gravação do tráfego ([camera-pi](camera-pi/)) | funciona |
| ❌ Vídeo local **depois de uma queda de energia sem internet** | **não funciona**: o RTSP fica travado até a câmera falar com a nuvem |
| ❌ Trocar senha / Wi-Fi sem o app | não funciona: o app só fala com a nuvem, e o ONVIF não permite |

A descoberta principal: depois de ligar, a câmera responde **`405 Method Not Allowed`** a qualquer
pedido RTSP e mantém o ONVIF (porta 5000) fechado até terminar uma conversa **criptografada** com
servidores `*.cloudlinks.cn`. Detalhes (em inglês) em [docs/cloud-handshake.md](docs/cloud-handshake.md).

## A câmera

- Vendida como "Yoosee" (app Yoosee), fabricada pela Gwell. Nome na rede `GWIPC-xxxxxxxxxx`, MAC começando com `F0:A8:82`.
- ONVIF: `Model: IPC`, `FirmwareVersion: 33.00.25`, H.264 1280×720 + áudio G.711 A-law.
- RTSP na 554 (`/onvif1`, `/onvif2`), **só UDP**; ONVIF na 5000.

## Dicas rápidas

- A senha do NVR precisa ter **só letras e números**. Com caractere especial, a câmera responde `400 Bad Request`.
- Versões novas do app Yoosee exigem caractere especial; o app Android **6.41.1** ainda aceitava senha só com letras e números.
- Use `-rtsp_transport udp`; por TCP dá `Nonmatching transport`.
- Para a câmera voltar sozinha depois de uma queda de energia, **ela precisa ter internet** (por enquanto).

## Ajuda procurada

- Alguém já **leu o firmware** de uma câmera Gwell dessa linha (33.00.x)?
- Existe alguma opção no `device.config` / `custom_setting.ini` que libere o RTSP sem a nuvem?
- Alguém já documentou o protocolo `cloudlinks` / `iotvideo` ou as chaves dele?

Issues e pull requests são bem-vindos, em português ou inglês.

## Licença

MIT. Use por sua conta e risco: abrir ou regravar a câmera pode estragá-la.
