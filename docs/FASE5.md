# Fase 5 — openSUSE (kiwi + Agama)

Adiciona a **5ª base** ao DistroForge: openSUSE Tumbleweed com o
instalador **Agama**. Fases 0–4 (Debian, Ubuntu, Arch) em
[`FASE3.md`](FASE3.md).

## A decisão de arquitetura

O plano original (§10 do [`PLAN.md`](PLAN.md)) dizia *"builder `kiwi` +
adapter Agama (JSON)"*. A pesquisa para a fase 5 mostrou que a premissa
sobre o KIWI estava **errada em um ponto importante**:

> O KIWI-NG **não gera "product media"** — ISO que resolve pacotes de
> repositório na instalação. Ele gera a *live ISO do instalador*; quem
> baixa os pacotes é o instalador (Agama aqui, Calamares nas outras bases).
> É o autor do próprio kiwi que diz isso no mailing list.

Ou seja, gerar uma ISO netinstall openSUSE **não é papel do kiwi**: é
exatamente o que a ISO oficial do Agama já é. E ela é publicada,
testada e vem com kernel, initrd, **shim assinado** (Secure Boot) e os
serviços do Agama habilitados.

Duas opções, decididas com o autor do plano:

| | esforço | risco |
|---|---|---|
| **Remaster da ISO oficial** (adotado) | baixo | baixo — caminho documentado pela própria openSUSE (`agama-iso-builder`, `xorriso -boot_image any replay`) |
| Build KIWI do zero | alto | root + loop devices + ~25 GiB e falha no bootloader fora de VM |

O que o DistroForge decide (produto, desktop, apps) vive no **perfil
JSON**, que é só um arquivo na raiz do medium — não exige reconstruir o
squashfs. Por isso o builder se chama `kiwi` (é a origem da base) mas
remasteriza, e a descrição `.kiwi` própria fica como evolução caso
precisemos customizar o meio.

## Como funciona

### `installers/agama.py` — o perfil

Escreve `overlay/autoinst.json`:

```json
{
  "product":  { "id": "Tumbleweed" },
  "hostname": { "static": "minha-distro-suse" },
  "software": { "patterns": ["kde"], "packages": ["MozillaFirefox", "git"] }
}
```

**Perfil parcial, de propósito**: o mínimo do Agama é `product` + (`root`
ou `user`), e idioma/usuário/particionamento ficam para o instalador
perguntar — mesmo comportamento do Calamares, cujo wizard pede usuário e
mostra a página de partições. Sem credencial fixada o Agama mostra
`Authentication: Not configured yet` e trava o botão Install até o usuário
configurar, em vez de instalar com uma senha que ninguém escolheu.

Dois mapeamentos não-óbvios:

* **patterns**: o catálogo guarda o pacote zypper (`patterns-kde-kde`, é o
  que o resolver soma e o zypper instala), mas o Agama quer o **nome curto**
  numa chave própria (`"patterns": ["kde"]`) — é o formato dos exemplos
  oficiais (`rust/share/examples/profile_tw.json`).
* **product id**: `Tumbleweed`/`Leap`/`MicroOS`, não o codename que o
  perfil neutro carrega em `variant`.

Validado contra o **schema oficial** do Agama, não só contra o bom senso:

```console
$ agama config validate --local autoinst.json   ; echo RC=$?
RC=0
$ agama config validate --local /tmp/bad.json   ; echo RC=$?
Error: Schema validation failed
  - [42] is not valid under any of the schemas ... /software/patterns
RC=1
```

### `builders/kiwi.py` — o remaster

1. copia o `autoinst.json` do overlay para a **raiz da ISO** (é de lá que o
   autoinstallador procura: `file:///run/initramfs/live/autoinst.json`);
2. edita o `boot/grub2/grub.cfg`;
3. baixa a ISO oficial uma vez em `~/.cache/distroforge/opensuse/`.

As entradas `linux` do menu já expandem `${live_options}`, então um único
`set` alimenta todas:

```grub
set default="Install openSUSE (x86_64)"
set timeout=60
set live_options="inst.auto=file:///run/initramfs/live/autoinst.json inst.self_update=0 console=ttyS0,115200 live.password=distroforge"
```

* `inst.auto` — carrega o perfil e (sem `inst.install=0`) segue para o
  install; `inst.self_update=0` mantém a ISO reproduzível.
* `live.password` — o `root` do live nasce com `password="!*"`, e o
  `live-password.service` aplica esta senha vinda do kernel cmdline. Sem
  ela não há como falar com a API (o ponteiro do Xorg não funciona, abaixo).
* `console=ttyS0` — o caminho de automação.

## O E2E, de ponta a ponta

```bash
.venv/bin/distroforge build opensuse.yaml --out out --force
bash df-poc/suse-e2e.sh out/minha-distro-suse-1.0-x86_64.iso
```

| etapa | resultado |
|---|---|
| ISO gerada | 875 MiB, remaster com perfil + boot params |
| GRUB | menu aparece, default = "Install openSUSE (x86_64)" |
| perfil carregado | `Name minha-distro-suse` · `Software: KDE Applications and Plasma Desktop, Requires 5.67 GiB` |
| config completa | `installation: ready`, `issues: []`, `questions: []` |
| install | **`"installation": "succeeded"`**, `"stage": "finished"` |
| disco | 6.89 GiB (qcow2) |
| boot do instalado | `minha-distro-suse login:` |
| login | **`usuario@minha-distro-suse:~>`** |
| sistema | `PRETTY_NAME="openSUSE Tumbleweed"` |
| KDE | `patterns-kde-kde-20260830` + `plasma6-desktop-6.8.3` (10 patterns) |
| apps | `MozillaFirefox-159.0.1`, `git-2.56.1` |
| repos | `cdn.opensuse.org/tumbleweed` + `update-tumbleweed` ativos |

O usuário não veio do perfil (é parcial): foi adicionado no live com

```console
$ printf '%s' '{"user":{"userName":"usuario",...}}' > /tmp/user.json
$ agama config load /tmp/user.json
$ agama install
```

`agama config show` então devolve a config **mesclada**: nosso
`product`/`hostname`/`software` + o `user`.

## Três armadilhas que custaram tempo

1. **O guard do sed era errado e a primeira ISO saiu sem a injeção.**
   A condição era `grep -q 'set live_options='`, mas o `grub.cfg` da
   openSUSE **já contém** essa string dentro do `hiddenentry "Set Live
   system password"` — então o `if` era sempre falso e o `sed` nunca
   rodava. A verificação manual da ISO gerada foi o que pegou; o teste
   agora cobre `grep -q 'inst.auto='`.
2. **O default do GRUB é "Boot from Hard Disk" em BIOS.** O bloco
   `if [ "${grub_platform}" != "efi" ]` põe essa entrada na posição 0, e o
   disco está vazio — a ISO ia pendurar60s e abortar. Em UEFI esse bloco
   nem existe, então um default **numérico** só serviria para uma
   plataforma; escolhemos pelo **título** (igual nas duas), com guard.
3. **O ponteiro do QEMU não chega ao Xorg nesta live** (mesmo diagnóstico
   do Calamares): `mouse_move` relativo,3 tentativas, **0 pixels**
   alterados. A UI do Agama ficou intocável — é por isso que o console na
   serial é parte do desenho, não enfeite. E a serial só responde depois
   que o `console=ttyS0` entra no cmdline; o `agama config load` devolve
   `RC=1` (`The cursor position could not be read`) só porque o spinner do
   Rust não sabe falar com essa TTY — o config é aplicado assim mesmo,
   provado pelo `agama config show`.

## O que muda para o usuário

* `distroforge init --base opensuse` já funcionava; agora `plan`,
  `generate` e `build` também, e o card da GUI saiu de "em breve".
* A base é `status: stable` — o tripwire
  `test_toda_base_estavel_tem_adapter_implementado` exige que builder e
  instalador continuem registrados.

## UEFI + Secure Boot (validado)

A ISO boota em **UEFI com Secure Boot ligado** (`OVMF_CODE.secboot.fd`, `q35`) e o
instalador do Agama sobe. Evidência em `df-poc/vm/susesb-serial.log`:

```
secureboot: Secure boot enabled
Kernel is locked down from EFI Secure Boot mode
Loaded X.509 cert 'openSUSE Secure Boot Signkey: da89dc82…'
Loaded X.509 cert 'openSUSE Secure Boot CA: 6842600d…'
*Install openSUSE (x86_64)
Command line: … inst.auto=file:///run/initramfs/live/autoinst.json
              inst.self_update=0 console=ttyS0,115200 live.password=distroforge
Welcome to Agama installer version 25+727.31ebf67f3! (ttyS0)
```

Confirma três coisas de uma vez: o shim/openSUSE é aceito pelo firmware (diferente
do Arch, que cai em "Security Violation"), o `set default="Install openSUSE (x86_64)"`
escolheu a entrada certa em BIOS **e** UEFI, e os boot params injetados chegam ao
kernel. Reproduzir: `bash df-poc/suse-secureboot.sh [iso]`.

## Pendências restantes

* `offline_fallback` — o Agama não tem `skip_if_no_internet`; sem rede o install
  falha. A ISO *offline* do Tumbleweed (4,5 GiB, com cache) é o caminho, ou
  `software.extraRepositories` apontando para um diretório no medium.
* Fedora (fase 6): `lorax` + kickstart/Anaconda.
