# Fase 6 — Fedora

Builder `lorax` (remaster da ISO netinst) + installer `anaconda`
(kickstart parcial). O `PLAN.md` estimava 3–4 semanas para a fase inteira
incluindo E2E; esta página cobre o **adapter** (o que já foi validado) e
deixa explicitado o que ainda falta.

## Por que remaster e não build do zero

O `lorax` gera o **boot.iso do instalador** — kernel + initrd com o
Anaconda + stage2 + bootloaders + shim —, não uma "product media". Quem
baixa os pacotes é o próprio Anaconda. Gerar essa ISO do zero seria
recriar o que a Fedora já publica testado (kernel, initrd, **shim
assinado** para Secure Boot, GRUB, `.treeinfo`), com root + loop devices e
minutos de lorax, sem ganho: o que o DistroForge decide (desktop + apps)
vive no **kickstart**, que é injetado como arquivo.

A própria Fedora documenta esse caminho — o `mkksiso` do lorax faz
`xorriso -boot_image any replay -map <kickstart>`.

## Por que não o `mkksiso`

O `mkksiso` faria o trabalho chato (editar os quatro `grub.cfg`,
reconstruir a imagem EFI, `implantisomd5`), mas a etapa da imagem EFI é o
`mkefiboot`, que roda `losetup`:

```
INFO:program:Running... losetup --find --show /tmp/efibootimg-…
INFO:program:losetup: failed to set up loop device: No such file or directory
ERROR:Running mkefiboot
```

Isso **não funciona em container rootless**: dentro do user namespace o
`mknod /dev/loop0` dá `EPERM` mesmo com `--privileged` (testado com
`podman` rootless; com `docker` rootful + `mknod` manual funciona, mas o
DistroForge roda em `podman`). E `--skip-mkefiboot` não é saída: sem ele
o `mkksiso` não emite `-append_partition 2` e a ISO perde o boot UEFI.

## O que o build.sh faz no lugar

1. **lê o volid** da ISO base (`xorriso -pvd_info`) — é ele que o
   `inst.ks=hd:LABEL=…:/ks.cfg` referencia; trocar um sem o outro faria o
   Anaconda não achar o kickstart;
2. **extrai a imagem EFI** (FAT) com `dd` direto da partição do El Torito
   (LBA em blocos de 2048 → setores de 512, daí o ×4 no `skip`);
3. **edita o `grub.cfg` de dentro da FAT** com `mcopy -o` do **mtools** —
   sem loop device. Este é o ponto: o caminho de boot do UEFI é
   firmware → imagem EFI do El Torito (uma FAT) → `\EFI\BOOT\BOOTX64.EFI`
   → `\EFI\BOOT\grub.cfg` **de dentro da FAT**. O `/EFI/BOOT/grub.cfg`
   da árvore ISO9660 é byte a byte igual, mas **não é o que roda** —
   adicionar `inst.ks=` só na árvore faria o BIOS funcionar e o UEFI não;
4. edita os `grub.cfg` da árvore (`/boot/grub2/grub.cfg` é o que o BIOS
   lê) com `-update`;
5. remasteriza: `-boot_image any replay` + `-append_partition 2` (a FAT
   editada como partição EFI no fim do disco) + `-boot_image any
   efi_path=--interval:appended_partition_2:all::` (o El Torito #2
   apontando pra ela) + `-map /ks.cfg` na raiz.

### Os dois ajustes de menu (os mesmos do `mkksiso -R`)

* `set default="1"` → `"0"`: o default do Fedora é *"Test this media &
  install Fedora"*, que roda `rd.live.check` (minutos de verificação de
  mídia) antes de instalar;
* `set timeout=60` → `3`: 60 s de contagem atrasa qualquer boot
  automatizado.

## O kickstart é parcial (de propósito)

```kickstart
network --device=link --activate

%packages
@^kde-desktop-environment
firefox
git
%end
```

Sem `storage`, sem `user`, sem `rootpw`. O QA oficial da Fedora chama
isso de *kickstart parcial*
(https://fedoraproject.org/wiki/QA:Testcase_kickstart_partial): sem
`storage` o instalador **obriga** a configurar o particionamento na hora.
É o mesmo contrato do Calamares e do Agama — quem monta a ISO escolhe
produto/desktop/apps, quem instala escolhe como instalar.

O `rootpw` fica fora de propósito: com `rootpw --lock` a senha de root
nasce travada e, se o usuário também não criar conta, o sistema instalado
fica **sem nenhum login possível**. Sem `rootpw` o spoke de senha é
obrigatório. O `%post` só carimba `/etc/distroforge-release` (o
`fedora-release` é dono do `/etc/os-release` e pode reescrevê-lo).

## Correções no catálogo

* **`@kde-desktop` → `@^kde-desktop-environment`** (idem gnome/xfce): o
  *environment* é o que aparece no **Software Selection** do Anaconda —
  com o *group* o desktop escolhido nem fica visível/editável ali, e o
  escopo do environment equivale ao `task-kde-desktop` do Debian. O PoC
  provou que a forma `@^` funciona no `%packages`.
* **`brave` e `vscode` fora do `pkgs.fedora`**: não existem nos repos
  Fedora; uma chave com pacote inexistente faria a transação do `dnf`
  abortar no meio da instalação. Saem pela chave, que é o mecanismo já
  existente de indisponibilidade (o item some da base).
* **`iso_size: 760 → 1203` e `release: 44 → 45`**: a ISO que usamos é a
  F45 (1.261.156.352 B = 1.202,7 MiB); o catálogo dizia 760 MB para a
  F44 — o site subestimava ~440 MB no download.

## Evidência

### Build real

```
$ distroforge build perfil.yaml --out out
volid: Fedora-E-dvd-x86_64-45
args:  inst.ks=hd:LABEL=Fedora-E-dvd-x86_64-45:/ks.cfg console=ttyS0,115200
imagem EFI: LBA 608997 (2048) x 26544 setores (512)
FAT: 4 ocorrências de inst.ks=
  /boot/grub2/grub.cfg: 4 inst.ks
  /EFI/BOOT/grub.cfg: 4 inst.ks
  /EFI/BOOT/BOOT.conf: 4 inst.ks
remasterizando...
guards: OK (El Torito BIOS+UEFI, /ks.cfg, inst.ks= nos grub.cfgs e na FAT)
```

ISO gerada: 1.261.174.784 B (a base + `ks.cfg`).

### Boot UEFI — o kickstart carrega

```
$ bash df-poc/uefi-bootcheck.sh out/minha-distro-1.0-amd64.iso
[    8.586963] dracut-initqueue: parse-kickstart WARNING: No device with link found for --device=link
         Starting anaconda-import-initramfs… stage of Anaconda via kickstart...
anaconda 45.30-1.fc45 for Fedora 45 started.
7) [!] Root password                     8) [!] User creation
```

O `WARNING: No device with link` é do estágio de initramfs (a NIC ainda
não enumerou); o NetworkManager sobe depois e a TUI mostra
`Conectado: ens3`. O essencial: **`stage of Anaconda via kickstart`** — o
Anaconda partiu do nosso kickstart — e a TUI listando `Root password` e
`User creation` como pendentes é exatamente o comportamento de kickstart
parcial.

### As três armadilhas do TUI (dirigindo pela serial)

O TUI do Anaconda é texto puro, mas dirigir ele por um socket não é
trivial. Três coisas que custaram tempo:

1. **Modo canônico com eco.** O que mandamos fica na linha até o Enter.
   Um `5` mandado sem Enter fica pendurado; o próximo `5\n` vira `55\n`,
   inválido, e o TUI só re-emite o prompt — parece que ele ignorou a
   tecla. Setas também não funcionam (o TUI não está em cbreak: os bytes
   voltam ecoados em vez de mover o cursor). Todo envio manda `Ctrl-U`
   antes; dentro do campo de senha o `Ctrl-U` é só mais uma tecla e
   submete campo vazio (`password is too short`), então lá vai **sem**
   Ctrl-U.
2. **O TUI só redesenha quando recebe tecla**, e a saída do boot se perde
   antes de a gente conectar (o serial é `server,nowait` e não guarda
   nada). Pior: um Enter vazio só re-emite o **prompt** — o driver lia um
   screen incompleto e concluía que um spoke não existia (mandou `b` com
   `Root password` ainda `[!]` e levou `Please complete all spokes`).
   O poke é o `r` (refresh), que o próprio prompt oferece e que repinta a
   tela inteira.
3. **Os spokes de disco já vêm escolhidos.** Com um disco vazio o
   Anaconda propõe `Use All Space` + `Btrfs` e o driver só confirma com
   `c`; e o `Root password` **volta sozinho ao resumo depois do Enter do
   confirm** (diferente dos spokes de disco, que pedem `c`) — mandar `c`
   ali cairia no resumo como tecla inválida.

Reproduzir: `python3 df-poc/fedora-drive.py --port 4446`.

### E2E de instalação completo

A ISO de produção (a do build acima, **sem** `rootpw --lock` — com ele o
spoke de senha some do TUI e o sistema instalado ficaria sem login
possível) foi dirigida do boot até o fim pelo `fedora-drive.py`:

```
$ bash df-poc/fedora-tui-vm.sh /tmp/fbuild/minha-distro-1.0-amd64.iso 4446 4447
$ python3 df-poc/fedora-drive.py --port 4446
→ Installation Destination já está [x]
→ Root Password ([!])            ← o kickstart parcial deixa o spoke pendente
   ~ 'Distr0F0rge2026\n'         ← 1º campo (sem Ctrl-U)
   ~ 'Distr0F0rge2026\n'         ← 2º campo; o Enter do confirm volta sozinho
→ b (begin installation)

Progress
Creating disklabel on /dev/vda      ← EFI + ext4 + btrfs, como no summary
Creating ext4 on /dev/vda2
Creating btrfs on /dev/vda3
Installing the software
[ 1673s] Installing rootfiles.noarch (2253/2253)
[ 1977s] Installation complete. Press ENTER to quit:
```

**2253 pacotes em ~33 min** (rede user-net do QEMU, baixando do mirror).
Depois do Enter o sistema reiniciou (`reboot: Restarting system`) e o
QEMU saiu por `-no-reboot` — o mesmo ciclo do E2E do openSUSE.

O disco instalado boota com `bash df-poc/fedora-installed-boot.sh`
(UEFI — o Anaconda instalou o grub na ESP, não existe boot BIOS nele).

### Assert no sistema instalado

Boot do disco (`fedora-installed-boot.sh`, serial 4448) → `fedora login:`
→ root com a senha do spoke → todas as asserções:

```
$ python3 df-poc/fedora-installed-check.py --port 4448
→ shell root já ativo
--- /etc/distroforge-release
NAME="Minha Distro"
PRETTY_NAME="Minha Distro 1.0"          ← o %post do kickstart
--- /etc/os-release
PRETTY_NAME="Fedora Linux 45 (KDE Plasma Desktop Edition)"
--- rpm -q plasma-workspace
plasma-workspace-6.8.4-2.fc45.x86_64    ← o desktop do perfil
--- rpm -q firefox git
firefox-162.0.2-1.fc45.x86_64
git-2.98.0-1.fc45.x86_64                ← os apps do perfil
--- uname -r
7.3.11-300.fc45.x86_64
--- lsblk
vda1 part vfat      ← ESP (grub + shim)
vda2 part ext4      ← /boot
vda3 part btrfs     ← raiz
=== asserções: OK
```

Três armadilhas do pós-install (todas na hora de logar):

1. **O login fica no tty1 (VGA), não na serial.** O kernel tem
   `console=ttyS0` (herdado do boot do instalador — está no `kernelopts`
   do grub.cfg), mas o systemd só sobe o getty no tty1. A serial fica
   muda até `systemctl start serial-getty@ttyS0.service`. Como não há
   shell antes disso, o comando foi digitado no tty1 via **HMP
   `sendkey`** do QEMU (`df-poc/hmp-type.py`).
2. **`sendkey` do QEMU 11 rejeita `caps-lock`** (`invalid parameter`) —
   e um envio VNC anterior deixou o Caps ligado, fazendo `root` virar
   `ROOT` (login recusado). O toggle foi pelo VNC com o keycode pc105 66
   (`vnc-type.py`); o RFB `KeyEvent` quer **keycode**, não keysym —
   mandar keysym digita tecla errada (foi o que produziu `it)))jreeeee`
   na primeira tentativa).
3. **O banner do agetty chega junto com o Enter** e o serial é
   `server,nowait` (não guarda): quem espera por `login:` depois do envio
   nunca vê. O check acumula o que chega no envio (`pending`).

## Addon do Anaconda — seleção de apps na hora de instalar

Sem addon, os apps ficam fixos no `%packages` do kickstart: diferente das
outras quatro bases (Calamares netinstall), o usuário não troca na hora
de instalar. O addon é a **API oficial** do Anaconda (não é fork): um
pacote Python em `/usr/share/anaconda/addons/<id>/` com um spoke TUI.

### Como o addon chega na ISO (o `updates.img`)

O caminho é o mesmo do `mkksiso -u` (verificado no código do lorax):

1. o builder gera `updates.img` — um **cpio.gz** da árvore do addon
   (`find . | cpio -o -H newc | gzip -9`); o `det_archive` do dracut
   reconhece o magic `\x1f\x8b` e o `unpack_archive` faz
   `gzip -dc | cpio -iumd` — **sem loop device e sem root** (o
   `mkefiboot` do `mkksiso` daria `EPERM` em container rootless);
2. o xorriso mapeia na **raiz** da ISO (`-map ... /updates.img`);
3. o cmdline ganha **`inst.updates=hd:LABEL=<volid>:/updates.img`** —
   é o que o `mkksiso -u` injeta; o dracut espera o device por LABEL
   (regra udev do `updates-genrules.sh`), copia e descompacta em
   `/updates`.

**Armadilha**: a primeira tentativa usou só o mapeamento em
`images/updates.img` (detecção automática do `anaconda_auto_updates`) e o
spoke **não apareceu** — essa detecção só roda em alguns caminhos de
montagem do stage2. O `inst.updates=` explícito é o caminho oficial.

### O que o addon faz

`org_distroforge_apps/tui/spokes/apps.py` — um `NormalTUISpoke` na
categoria `Software` que:

- lê o `apps.json` gerado no build (`prepare` do `LoraxBuilder`): os apps
  disponíveis na base com `pkgs.fodora` e quais são os defaults do perfil;
- pré-marca o que o payload/kickstart já pediu;
- no `apply()`, leva a marcação para o payload
  (`payload.get_packages_selection()` → ajusta `selection.packages` →
  `set_packages_selection`) — os apps são pacotes soltos, então os
  desmarcados saem de `packages` e o resto do kickstart fica intacto.

O spoke é não-bloqueante (`completed=True`): nunca impede o `b`.

### O que o `apply()` escreve (e o que NÃO pode)

A escrita no payload é **aditiva** — esta é a parte sensível, toda
descoberta no E2E de 2026-12-29:

* **Nunca remover** de `selection.packages` com `set(packages) - catalog`.
  O `packages` do payload tem os pacotes que o **environment também pede**
  (o dnf expande o `@^env` ali); removê-los deixava a seleção
  inconsistente e a **resolução da transação caía no `b`** — o guest
  resetava, a VM caía no boot da ISO e o disco ficava **vazio** (nem as
  partições eram criadas). Isolado comparando três builds: com o
  `set_packages_selection` inócuo (escrevendo o selection original) o `b`
  aceitava; com a remoção, caía; sem abrir o spoke, aceitava.
* O que **funciona**: `selection.packages = list(packages) + sorted(want
  - set(packages))` (só adiciona) e os apps desmarcados em
  `selection.excluded_packages`, que o dnf tira da transação sem tocar no
  resto.
* O **`execute()` não escreve**: ele também roda *immediately after
  initialize* em install de kickstart (antes do payload estar pronto) —
  escrever ali derrubava o `b` também. Só o `check` (mesmo padrão do
  `SoftwareSpoke`).
* O **toggle escreve também** (`_toggle` → `_write_selection`): neste TUI
  o `apply()` (chamado no fechamento do spoke) nem sempre roda — o toggle
  é o ponto que sabemos que acontece (o status "N of 38" muda nele).

### E2E de instalação — o app extra entra de verdade

```
$ python3 df-poc/fedora-drive.py --port 4446 --extra-app neovim --apps-json ...
→ Applications (spoke 3) + marca neovim
  (paginando a lista de apps)          ← a lista de38 paginava; sem
  (paginando até o fim da lista)        avançar, o Enter do número era
  Neovim: toggle enviado                consumido pelo scroll
→ b (begin installation)
[ 617s] Installing ... (1297/2279)      ← 2279 RPMs = +26 sobre as2253
                                          do kickstart puro (o neovim
                                          e suas dependências)
```

Boot do disco instalado + login root:

```
$ rpm -q firefox git neovim
firefox-162.0.2-1.fc45.x86_64          ← do perfil (kickstart)
git-2.98.0-1.fc45.x86_64               ← do perfil (kickstart)
neovim-0.13.0-2.fc45.x86_64            ← marcado NO SPOKE do addon
$ cat /etc/distroforge-release
NAME="Minha Distro"
PRETTY_NAME="Minha Distro 1.0"
```

Ou seja: o usuário trocou os apps na hora de instalar e o sistema
instalado saiu com o que ele pediu — o mesmo contrato do Calamares nas
outras quatro bases.

### Armadilhas do TUI neste addon (todas no E2E)

1. **A lista de apps paginava** (`Press ENTER to continue`): o Enter que
   vinha junto com o número era consumido pelo scroll e o toggle nunca
   acontecia. O driver avança as páginas até o prompt do spoke antes de
   mandar o número — e antes de fechar com `c` (o 1º `c` também era
   consumido pelo scroll; o 2º fechava).
2. **O `c`/`b` podiam cair dentro do spoke**: o `wait_for` genérico
   ("Please make a selection") casava com o prompt do **spoke** (que tem
   o mesmo texto) e não com o do resumo — o `b` ia para dentro do spoke e
   era ignorado. O padrão do resumo é `['b' to begin installation]`.
3. **O monitor do `Installation complete`**: o TUI do Fedora diz
   *"Installation complete. Press ENTER to quit"* — o `finished
   successful` do Agama não casa, e o monitor dava timeout no install
   bem-sucedido.

## O que ainda falta

* ~~**E2E de instalação**~~ — **fechado**: o `fedora-drive.py` dirigiu a
  TUI até `Installation complete` e o `fedora-installed-check.py` passou
  em todas as asserções no sistema instalado (ver seções acima).
* **`status: soon` → `stable`**: o E2E acima foi a condição — hoje é o
  próximo passo. Hoje o card do Fedora não aparece no site (o
  `CatalogTable` lista só `stable`).
* ~~**Catálogo: cinnamon/mate/lxqt e sway/i3 no Fedora**~~ — **fechado**
  (commit `7e8db57`): environments do comps do F45 confirmados no
  `primary.xml`/`comps`, `i3-wm` (Debian) → `i3` (Fedora), teste novo
  congela os nomes.
* ~~**Addon do Anaconda**~~ — **fechado**: o `org_distroforge_apps` traz o
  spoke "Applications" no TUI (via `updates.img` + `inst.updates=`, o
  caminho do `mkksiso -u`), o usuário troca os apps na hora de instalar e
  o E2E provou com o `neovim-0.13.0` no sistema instalado (ver seção
  acima). As três armadilhas do `apply()` estão documentadas — a remoção
  direta de `selection.packages` derrubava o install.
* **GNOME/… no addon**: o spoke lista os apps do catálogo; os desktops
  seguem no `%packages` do kickstart (o `Software selection` stock do
  TUI continua sendo a tela deles).
