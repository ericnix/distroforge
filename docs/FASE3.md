# Fase 3 — Arch Linux e Ubuntu

> Status: **Ubuntu validado** — ISO de 1,4 GB boota, autologin funciona,
> Calamares abre com o branding e a tela de partições reconhece o disco.
> **Arch**: ISO gerada, `switch-root` OK; boot travava no `systemd-firstboot`
> (corrigido, reconstrução em curso).

## Arch Linux

O plano assumia "Arch usa Calamares como o EndeavourOS". Na prática, o
`calamares` **saiu dos repositórios oficiais** do Arch e vive só no AUR
(3.4.2). O builder precisou de um pipeline próprio.

### Pipeline do calamares (AUR → repositório local)

1. `makepkg` compila o pacote do AUR como usuário `builder` (makepkg não roda
   como root).
2. O `.pkg.tar.zst` é copiado para `~/.cache/distroforge/aur/` (cache entre
   builds).
3. Um repositório local é montado em `/build/localrepo` com `repo-add`.
4. O `pacman.conf` do perfil aponta para `file:///build/localrepo`, então o
   `mkarchiso` consegue instalar `calamares` no airootfs.

### Ajustes que o archiso exige

| Item | Motivo |
|---|---|
| `syslinux/syslinux.cfg` e `efiboot/loader/entries/*.conf` | `mkarchiso` valida o perfil e aborta sem eles |
| `syslinux` em `packages.x86_64` | boot BIOS |
| `etc/mkinitcpio.conf` com hook `archiso` | sem ele o initramfs não monta a mídia e cai em *emergency mode* |
| `NetworkManager.service` habilitado | netinstall sem rede falha |
| serviço `distroforge-live.service` | prepara autologin/sessão só quando `/run/archiso` existe |

### Podman rootless

`mkarchiso` usa `pacstrap`/`arch-chroot`, que montam `devtmpfs` e `sysfs`. Em
user namespace isso dá `permission denied`. O build aplica um patch de texto
nesses dois scripts, trocando:

- `mount -t devtmpfs` → `mount --bind /dev`
- `mount -t sysfs` → `mount --bind /sys`
- `devpts`/`shm` → no-op (já vêm do bind)

Detalhe: `--rbind` deixa submounts presos e o cleanup do `mkarchiso` bate em
*I/O error*; o bind simples resolve.

### Sessão live

`archiso` autologa como **root**, então o instalador sobe sem sudo:

```
ConditionPathExists=/run/archiso
→ distroforge-live-setup (getty autologin root + profile.d/xinit)
```

O serviço existe no sistema instalado, mas a condição impede que rode fora do
live.

## Ubuntu

O Ubuntu usa o mesmo `live-build` do Debian, com ajustes:

```bash
lb config --mode ubuntu --distribution noble \
  --mirror-bootstrap http://archive.ubuntu.com/ubuntu/ \
  --mirror-chroot    http://archive.ubuntu.com/ubuntu/
```

- componentes: `main restricted universe multiverse`
- firmware: `linux-firmware` (não os pacotes `firmware-*` do Debian)
- `ubuntu-keyring` no container de build
- `calamares-settings-debian` existe no universo do Ubuntu, então a lista de
  pacotes do live é a mesma
- kernel: `--linux-packages "linux-image linux-headers" --linux-flavours generic`
- `--apt-recommends false` (dictionaries-common quebra o postinst no chroot)

### Workarounds de container (user namespace)

| Problema | Workaround |
|---|---|
| `apt-key` não escreve em `/dev/null` (arquivo comum, `mknod` proibido) | wrapper do `debootstrap` faz bind do `/dev/null` real |
| `gpgv`/`gpg` ausentes no minbase | `--debootstrap-options "--include=gpgv,gnupg"` |
| verificação de assinatura falha mesmo assim | `--apt-secure false` no build; `sources.list` limpo é sobrescrito no overlay |
| `dictionaries-common` falha no postinst | `--apt-recommends false` |

### Causa raiz de todas as falhas de rede: placa não gerenciada

O `network-manager` do Ubuntu traz
`/usr/lib/NetworkManager/conf.d/10-globally-managed-devices.conf`:

```
[keyfile]
unmanaged-devices=*,except:type:wifi,except:type:gsm,except:type:cdma
```

Resultado: a placa ethernet (`ens3`) fica **DOWN e "unmanaged"**, a live não
tem rede e o `apt` do sistema instalado falha com
`Temporary failure resolving 'archive.ubuntu.com'` (1095 falhas no log).
O Debian não tem esse arquivo, por isso funcionava. O overlay sobrescreve com
`unmanaged-devices=` (gerencia tudo).

### Descobertas do live Ubuntu

- `sfdisk` não vem no `util-linux` do Ubuntu: está no pacote **`fdisk`**, e o
  backend `pmsfdiskbackendplugin` do Calamares depende dele. Sem `fdisk` o
  instalador mostra "There are no partitions to install on" mesmo com disco.
- o `initrd.img` do live não incluía `virtio_blk`/`ata_piix` (só `ahci`),
  mesmo com `MODULES=most`. Correção: `/etc/initramfs-tools/modules` no overlay
  com `virtio*`, `ata_piix`, `ahci` e `sd_mod`; o rebuild do live-build roda
  depois dos includes, então os módulos entram. Disco virtio (`/dev/vda`)
  passa a ser detectado.
- `libpwquality` precisa do dicionário do **`cracklib-runtime`**; sem ele a
  tela de usuário mostra "error loading dictionary" e o Next fica bloqueado.
- **`partition.conf` explícito**: o pacote `calamares` e o
  `calamares-settings-debian` não trazem nenhum `.conf` de módulo de
  particionamento. Com os defaults do binário, o Ubuntu gerou **só swap**
  (13,6 GiB como "Free Space", sem partição raiz) e o `unpackfs` falhou com
  `rsync failed with error code 11`. O adapter agora grava
  `defaultFileSystemType: ext4`, `initialSwapChoice: none` e um
  `partitionLayout` explícito com uma única partição raiz (`100%`, ext4).

  Confirmado no Summary: `After: rootfs 19,99 GiB ext4` + GRUB no MBR,
  igual ao comportamento do Debian.
- **`packages.conf` por base**: a lista de remoção herdada do
  `calamares-settings-debian` trazia `live-task-localisation` e
  `live-task-recommended`, que não existem no Ubuntu — o `apt-get remove`
  retornava 100 e o módulo parava **antes** de instalar os programas do
  netinstall. O adapter agora gera o `packages.conf` por base.

### Sessão errada no SDDM: tela preta após o login

Depois de a instalação chegar a 100%, o sistema instalava, boota no SDDM e o
login caía em **tela preta com cursor**. O `state.conf` do SDDM mostrava
`Session=/usr/share/xsessions/openbox.desktop`.

Causa: o live é montado com o pacote `openbox` para "dar uma sessão gráfica ao
Calamares", mas na prática o live sobe com
`xinit /usr/local/bin/distroforge-session` — um script que só executa o
`calamares`. **Ninguém inicia o window manager.** O pacote só servia para
embarcar `openbox.desktop` no squashfs, que o `unpackfs` copiava para o sistema
instalado junto com o `plasma.desktop` do netinstall.

Com duas sessões, o SDDM escolhe a primeira em ordem alfabética:
**Openbox < Plasma** → `openbox-session` sem configuração nenhuma → tela preta.

Correção: `openbox` saiu de `LIVE_PACKAGES` (commit `d286d0b`). Quem quiser
openbox como desktop escolhe no `packagechooser` e o `netinstall` o instala no
alvo, onde ele é a única sessão.

Diagnóstico útil: `journalctl -b -u sddm` mostra
`Session "/usr/share/xsessions/….desktop" selected, command: "…"`, e
`/var/lib/sddm/state.conf` guarda a última sessão usada.

### Pendência do initramfs

A ISO boota, o `user-setup` cria o usuário e o Calamares abre com o branding.
Mas o instalador não enxerga nenhum disco: o `initrd.img` do live foi gerado em
modo **`dep`** (só o hardware do container, `ahci`), sem `virtio_blk` nem
`ata_piix`.

Correção proposta: um hook `*.hook.chroot` que force
`MODULES=most` em `/etc/initramfs-tools/initramfs.conf` e rode
`update-initramfs -u -k all` **depois** dos includes e antes do empacotamento.

### Causa do `sources.list` vazio (confirmada)

No fim do build, `lb chroot_archives remove` executa
`Create_apt_sources_list binary`, que usa **`LB_MIRROR_BINARY`**. Como só
passávamos `--mirror-bootstrap` e `--mirror-chroot`, a variável ficava vazia e o
arquivo saía como `deb  noble main restricted universe multiverse` — o apt
abortava com "Malformed entry 1".

Correção: passar também `--mirror-binary`, `--mirror-binary-security` e os
equivalentes `--parent-mirror-binary*`.

## Como reproduzir

```bash
distroforge init --base arch --desktop kde --apps firefox,git \
  --name "Minha Distro Arch" --out arch.yaml
distroforge build arch.yaml --out out
python3 scripts/qemu-install-test.py out/minha-distro-arch-1.0-amd64.iso
```

O primeiro build compila o Calamares do AUR (~10 min); os seguintes usam o cache.

## Validação do Ubuntu (fase 1 completa)

Ciclo completo automatizado, do build ao desktop:

1. `distroforge build ubu.yaml` → ISO de 1,4 GB;
2. wizard do Calamares via VNC (`/tmp/ubu-full.py`) → instalação a **100% "Done"**;
3. boot do disco instalado → **SDDM** com o usuário criado;
4. login → **KDE Plasma** no ar (painel, relógio, wallpaper).

Evidências em `df-poc/vm/ubu-verify/` (`01-boot` … `11-desktop`) e o disco em
`df-poc/vm/ubu-full.qcow2` (4,5 GB).

Bugs encontrados e corrigidos nesse ciclo (cada um com teste):

| Commit | Bug |
|---|---|
| `3b95279` | sem `partitionLayout` o Ubuntu gerava só swap, sem raiz |
| `54669c2` | `packages.conf` trazia `live-task-*`, inexistente no Ubuntu |
| `faac04d` | `resolv.conf` era symlink do stub do `resolved` (127.0.0.53) |
| `605274f` | `nsswitch` com `resolve [!UNAVAIL=return]` bloqueava o DNS |
| `d413875` | `networkcfg` regravava o `resolv.conf` por cima do overlay |
| `5930fb4` | `network-manager` marcava a placa ethernet como *unmanaged* |
| `d286d0b` | `openbox` no live vazava `openbox.desktop` → SDDM escolhia Openbox |

## Arch (fase 1 completa — validado de ponta a ponta)

Validação no mesmo formato do Ubuntu, com o wizard automatizado por VNC:

1. ISO buildada e bootada (`-vga std -vnc`)
2. Wizard atravessou as 8 páginas: Welcome → Location → Keyboard →
   Partitions → Users → Package selection → Summary → Install
3. Instalação a **100% "Done"** — mas "Done" sozinho não prova nada (ver
   abaixo), então o disco foi medido: **11,2 GB** contra 2,5 GB da
   rodada em que nada era instalado
4. Boot **só do disco instalado** (sem a ISO) → `grub` + `mkinitcpio` +
   `systemd` no ar
5. **Display manager na tela** — o greeter do `plasmalogin` com relógio,
   data e wallpaper do Plasma (629 KB de screenshot,106 mil cores
   distintas — contra3,8 KB de um tty preto)
6. **Login** com `usuario` / `Distr0F0rge2026`
7. **Sessão KDE Plasma no ar**: painel com launcher/tasks/Dolphin,
   system tray completo, relógio e calendário

Capturas em `df-poc/shots/final/`.

### Como a UI do instalador foi automatizada

Duas ferramentas, cada uma para um problema que a outra não resolvia:

- **vncdotool** (`api.connect("127.0.0.1:N")`, teclas `pgup`/`ctrl-a`):
  clica e captura, mas **não envia letras** (`keyPress("l")` não chega —
  só combinações como `ctrl-c`). Serve para dirigir o wizard.
- **monitor do QEMU** (`-monitor tcp:...,server,nowait` + `sendkey`):
  digita qualquer coisa no console. Serviu para logar no sistema
  instalado e rodar `pacman -Q` / `systemctl` — foi o único caminho
  para ver que "Done" não queria dizer sucesso.

Um terceiro atalho que não funcionou: ler os screenshots com o tool de
imagem devolvia **outro arquivo** (cache) — a leitura só ficou confiável
copiando para um nome único antes, ou analisando programaticamente com
PIL (tamanho, hash md5, posição da barra de destaque da sidebar).



O `switch-root` **funciona** — o initramfs monta `/dev/sr0` e o airootfs, e o
sistema chega ao live. O boot então parava num outro ponto: o
`systemd-firstboot` (ordenado antes de `sysinit.target`) ficava em tty pedindo
timezone, porque o airootfs não tinha os arquivos que o releng do archiso traz:

- `/etc/localtime` → symlink para `/usr/share/zoneinfo/UTC` (sem ele, pergunta o timezone)
- `/etc/locale.conf` (`LANG=C.UTF-8`) (sem ele, pergunta o locale)
- `/etc/hostname` (sem ele, pergunta o hostname)
- `/etc/shadow` com `root::` — campo de senha **vazio**, não `!`; root travado
  faz o firstboot perguntar a senha do root

Correção no commit `9a2191c`. Como o `archiso` monta o prompt no console
(`console=ttyS0`), o sintoma era um shell parado no serial, não uma mensagem de
erro — fácil de confundir com falha de switch-root.

### Cadeia de bugs do live Arch (todos corrigidos)

Depois do firstboot, cada camada revelou o próximo problema. O sintoma final
era sempre "tela preta", então o diagnóstico foi serial interativo
(`-serial tcp:...` + `systemctl status`):

| Commit | Bug | Evidência |
|---|---|---|
| `9a2191c` | faltavam `hostname`/`locale.conf`/`localtime`/`shadow` | `systemd-firstboot` parado pedindo timezone |
| `c1d6926` | `openbox` no live vazava `openbox.desktop` | SDDM escolhia Openbox → tela preta |
| `46e77ae` | script de live sem bit de execução | `status=203/EXEC` na unit |
| `42996ae` | drop-in do `getty@tty1` sem `daemon-reload` | agetty padrão no tty1, `startx` nunca rodava |
| `a652e87` | `python` ausente no `packages.x86_64` | `libpython3.14.so.1.0 => not found`, Xorg saía com 0 |

### O Calamares do AUR não é o do Debian

Com a fonte no lugar, o instalador subiu — e mostrou **tela cheia de
"Calamares Initialization Failed"** listando três módulos:
`packagechooser`, `initramfscfg` e `initramfs`. O `settings.conf` que
gerávamos valia para o Debian e não para o Arch:

| O que o Debian tem | O que o AUR tem |
|---|---|
| `packagechooser` (escolhe o desktop) | **não existe** |
| `initramfscfg` / `initramfs` | `initcpiocfg` / `initcpio` |

Três problemas em cascata, todos invisíveis até a fonte corrigir a tela:

1. **A sequência abortava** — o Calamares lista os módulos que não achou e
   a UI fica inutilizável. Corrigido com `MODULE_ALIASES`/`MISSING_MODULES`
   por base em `calamares.py`.
2. **Sem `packagechooser`, ninguém instalava o desktop.** No Debian é ele
   que entrega `task-kde-desktop`; no Arch a escolha passou para o
   **netinstall**, que ganhou o grupo "Ambiente gráfico" com os itens de
   `graphical_for()` pré-marcados pelo `desktop` do perfil.
3. **Sem `packages.conf`, o módulo caía no default `backend: dummy`.** O
   dummy só escreve no log: o netinstall escolheria os pacotes e *nada*
   seria instalado — nem desktop, nem apps. Além disso o alvo sai do
   squashfs **sem `/var/lib/pacman/sync`**, então o `update_db: true`
   (um `pacman -Sy`) é obrigatório senão o `pacman -S` falha com
   *"target not found"*.

E um quarto, só aparece depois de tudo instalado: no Arch o preset do
systemd é `disable *` e **o `displaymanager` do Calamares só configura
autologin — ele não habilita a unit**. No Debian/Ubuntu o postinst do
`sddm` faz isso sozinho; no Arch o sistema instalado subiria no getty,
sem tela de login. Resolvido com `services-systemd.conf` listando as units
candidatas (`plasmalogin`, `sddm`, `gdm`, `lightdm`) — o módulo suprime
silenciosamente as que não existirem.

Nota de diagnóstico: o `plasma-meta` do Arch não puxa `sddm`, mas puxa
`plasma-login-manager` (o `/usr/bin/plasmalogin`), e o
`displaymanager.conf` do próprio pacote AUR já o lista — por isso a
candidata correta é `plasmalogin.service`.

### Uma URL só na checagem de rede é ponto único de falha

Com a rede no ar e o `nm-online` antes do `xinit`, a página **continuava**
marcando *"not connected to the Internet"*. A causa: a `welcome.conf` do
AUR traz `internetCheckUrl: http://example.com` — **uma URL só**, e neste
ambiente `example.com` simplesmente não resolve:

```
$ getent hosts example.com      →  (nada)
$ curl -sI http://example.com   →  rc=000 em 88 ms
$ curl -sI https://archlinux.org →  HTTP/2 200
```

O `welcome` marca `hasInternet=false` para sempre, e é `hasInternet` que
libera o `update_db` (`pacman -Sy`) do módulo `packages`. Sem o `-Sy` o
`pacman -S` do alvo falha com *"target not found"* — o squashfs sai sem
`/var/lib/pacman/sync`. Ou seja: **um domínio fora do ar derrubaria a
instalação inteira**, não só exibiria um aviso.

Correção: geramos a `welcome.conf` nas bases pacman com `internetCheckUrl`
como **lista** (`distroforge-site.pages.dev`, `archlinux.org`,
`example.org`). O próprio Calamares documenta o recurso: as URLs são
testadas em sequência e basta **uma** responder.

O Debian/Ubuntu não tem o problema porque o `calamares-settings-debian`
sequer inclui `internet` na lista `check`.

### Três barreiras entre o `users` e o `bootloader`

Com o `sudo` e as fontes resolvidos, a instalação avançou até o job
`packages` — e morreu em *"Package Manager error"*. Cada uma das três
causas seguintes só se manifesta no **alvo**, nunca no build, e cada uma
foi confirmada com um teste no chroot do disco que falhou.

**1. Mirrorlist sem nenhum servidor ativo.** O `pacman-mirrorlist`
(20260610) vem com **todos os 425 servidores comentados** — quem instala
é esperado escrever o próprio (o `archinstall` faz; o mkarchiso não toca
no arquivo). O erro era `no servers configured for repository`.

Um teste A/B me corrigiu: escrevi o `resolv.conf` com nameservers e
rodar o `pacman -Sy` de novo **continuou falhando igual** — o problema
não era DNS. Só olhar o mirrorlist (0 linhas `^Server`) revelou a causa.
O build não cai nisso porque o `Include` resolve no **container**, cuja
mirrorlist da imagem tem servidores ativos; o alvo recebe a do pacote.

**2. `resolv.conf` sem nenhum nameserver.** O squashfs traz o default do
sistema — só comentários. No live o NetworkManager reescreve em runtime,
mas o alvo recebe o do squashfs, e o Calamares **não copia** o do host
(confirmedo: `libcalamares.so` não tem nenhuma string `resolv`). É a
mesma correção que já aplicávamos no Debian/Ubuntu.

**3. `/boot` vazio no alvo.** O mkarchiso apaga **todo** o `/boot` do
airootfs antes de gerar o squashfs:

```bash
# Delete all files in /boot
[[ -d "${pacstrap_dir}/boot" ]] && find "${pacstrap_dir}/boot" -mindepth 1 -delete
```

O kernel vai só para a ISO (`arch/boot/x86_64/`). Como o alvo nasce do
`unpackfs`, ele chega **sem `/boot/vmlinuz-linux`**. Testado no alvo:

```
$ mkinitcpio -P
==> ERROR: Invalid option -k -- '/boot/vmlinuz-linux' must be readable
$ ls /usr/lib/modules/*/vmlinuz
/usr/lib/modules/7.3.6-arch1-1/vmlinuz      ← o kernel está aqui
```

O preset (`ALL_kver="/boot/vmlinuz-linux"`) e o `grub-mkconfig` (que
procura `/boot/vmlinuz-*` para gerar a entrada de boot) dependem do
arquivo. Um `shellprocess` o copia de `/usr/lib/modules` antes de
`initcpiocfg`.

Detalhe que custaria uma hora: o expander do `shellprocess` usa `$` como
**símbolo de macro** (`StringExpander`: *"`$` as macro-symbol"*), então
qualquer `$var` no script viraria "variável não definida" e abortaria o
job. O comando foi escrito sem nenhum `$`.

**Lições** — o padrão se repete três vezes:

- **Testes A/B no alvo real valem mais que leitura de código.** O teste
  do `resolv.conf` *refutou* minha própria hipótese e apontou para o
  mirrorlist; sem ele eu teria commitado uma correção que não resolvia.
- **O build validar nada não significa que o alvo valide.** O `Include`
  resolve no container e o `unpackfs` copia o squashfs — os dois caminhos
  de leitura do `pacman.conf` são diferentes.
- **`/boot` vazio é invisível até o mkinitcpio.** Nenhum teste de
  geração pega isso; só rodar o instalador até o fim.

### O install mostrava "Done" sem instalar nada

Com o mirrorlist e o `/boot` resolvidos, o install chegou a **"Done 100%"**
— e o sistema instalado **não tinha nenhum pacote escolhido**:

```
# pacman -Q plasma-meta kde-applications firefox git
error: package 'plasma-meta' was not found
error: package 'kde-applications' was not found
error: package 'firefox' was not found
error: package 'git' was not found
```

Duas causas, ambas confirmadas com comandos rodados **dentro do sistema
instalado** (via `sendkey` do monitor do QEMU — o vncdotool não envia
letras).

**1. Keyring do pacman inexistente.** O `pacman-key --init` do
`BUILD_SCRIPT` roda no **container**, então o squashfs sai **sem
`/etc/pacman.d/gnupg`** (confirmado: o diretório tem só o `mirrorlist`).
Sem keyring:

```
warning: Public keyring not found: have you run 'pacman-key --init'?
error: required key missing from keyring
error: failed to commit transaction
```

O `pacman -Sy` passa porque os DBs são `DatabaseOptional` — só os
**pacotes** exigem assinatura. E o pior: o backend `pacman` do Calamares
usa `target_env_process_output` em vez de `check_target_env_call`, que
**não propaga** o `CalledProcessError` — por isso o install mostrou
"Done" com zero pacotes instalados. O backend `apt` (validado no Ubuntu)
usa `check_target_env_call` e teria falhado barulhentamente.

Correção validada no próprio sistema instalado: sem keyring o
`pacman -S htop` falha; depois de `pacman-key --init` +
`--populate archlinux` ele instala normalmente.

**2. `services-systemd` rodando antes do `packages`.** No Arch o display
manager vem do netinstall (`plasma-meta` puxa `plasma-login-manager`) e
os pacotes Arch **não se habilitam sozinhos** (o Debian/Ubuntu não tem
esse problema: o postinst do `sddm` habilita a própria unit). Habilitar
antes de instalar falha — e a falha é suprimida por a unit ser
não-mandatória:

```
# systemctl is-enabled display-manager.service
not-found
# systemctl status plasmalogin
Unit plasmalogin.service could not be found.
```

O `default.target` estava correto (`graphical.target`, que tem
`Wants=display-manager.service`) — faltava só o symlink, que o
`systemctl enable` não conseguiu criar.

**3. Sync db apagado e `hasInternet` false.** O mesmo
`_cleanup_pacstrap_dir` que apaga o `/boot` apaga também
`/var/lib/pacman/sync` — o alvo nasce sem os DBs. Eles seriam baixados
pelo `update_db` do `packages`, que **só roda se `hasInternet`** — flag
que o `welcome` grava uma única vez ao carregar a página.

Nesta rodada a flag ficou `false` e o `-Sy` foi simplesmente pulado: o
`/var/log/pacman.log` do alvo começa direto em `pacman -Rs
mkinitcpio-archiso`, sem nenhuma linha de `-Sy`. Resultado: `pacman -S`
com "target not found", erro engolido, "Done" de novo.

A causa raiz da flag continua aberta — a rede e as URLs do `welcome`
funcionam (testado com `curl` dentro do guest: `https://archlinux.org`
devolve a página inteira). O `-Sy` saiu do `shellprocess`, fora da
dependência da flag: sem rede o install agora **aborta com mensagem
visível**, em vez de mostrar "Done" sem instalar nada.

**Lições**:

- **"Done" não é sucesso.** O backend `pacman` engole o erro do
  `pacman -S`; só verificando o sistema instalado (`pacman -Q`) a falha
  apareceu. Um teste que só olha a UI do instalador passaria.
- **O build rodar no container não valida o alvo.** O `pacman-key --init`
  funcionou perfeitamente no build — e continuou inexistente no alvo.
- **A ordem dos jobs importa.** Instalar antes de habilitar é óbvio
  escrito, mas a sequência veio do profile do Debian, onde o DM se
  habilita sozinho.

### A rede tinha que estar no ar antes do X

Com a fonte e os módulos certos, a página de boas-vindas apareceu com
*"The system is not connected to the Internet"*. A rede **funcionava** —
`nmcli` reportava `full`, DNS resolvia, `ens3` com `10.0.2.15` — só que a
checagem do `welcome` roda **uma única vez** ao carregar a página e grava
`hasInternet` no global storage. O X subia junto com o getty, antes do
NetworkManager terminar de configurar a placa, e a marcação ficava
`false` para sempre.

Isso não é cosmético: é `hasInternet` que libera o `update_db`
(`pacman -Sy`) do módulo `packages`. Sem ele, o `pacman -S` do alvo falha
com *"target not found"* — o squashfs sai sem `/var/lib/pacman/sync`.

Correção no `distroforge-live-setup`: `nm-online -q --timeout=30` antes
do `xinit`. Sem `-s`, que só esperaria o *startup* do NM (o estado
`CONNECTED_SITE`); a checagem HTTP do welcome precisa da conectividade
plena (`CONNECTED_GLOBAL`), que o journal mostrou chegando 3 s depois.
Com timeout e `||` o instalador segue mesmo sem rede, para não travar o
live numa máquina sem cabo.

Dois detalhes que custaram tempo:

- **`file_permissions` do `profiledef.sh` é obrigatório.** O mkarchiso copia o
  airootfs com `cp -af --no-preserve=ownership,mode` — os bits de execução do
  profile são descartados de propósito e só a lista do `profiledef.sh` os
  re-aplica.
- **`daemon-reload` antes do getty.** O systemd constrói a transação de boot e
  carrega `getty@tty1` antes do nosso script escrever o drop-in; sem recarregar
  ele ignora o arquivo (e até avisa: *"drop-ins changed on disk"*).

O `calamares` do AUR linka `libpython` (os módulos `bootloader`,
`displaymanager` e `fstab` são Python), mas o PKGBUILD não declara `python`
como dependência — o `pacman` não puxa nada e o binário morre em `ldd`.

### Causa raiz do "display não inicializado": fontes ausentes

O sintoma era o QEMU exibindo *Guest has not initialized the display (yet)*,
o `fb0` em `blank=4` e o `crtc-0 active=0`, com o `calamares` e o `Xorg`
vivos no serial. Diagnóstico longo e **enganado por completo**: testei
`MODULES=(bochs)` no initramfs, troquei `-vga std` por `cirrus` e `bochs-display`,
escrevi lixo em `/dev/fb0` e em `0xb8000`, desliguei o blank à mão — nada
mudou, porque o problema não era de vídeo.

A pista certa estava na cor das capturas. O placeholder do QEMU é preto
(96,6% dos pixels) com texto cinza-claro; as capturas do Arch tinham 84%
de `#efefef` e 11% de `#0b0f1a` — **a UI do Calamares estava sendo
renderizada o tempo todo**. O texto, porém, saía inteiro em caixas vazias
(*tofu*): o Qt não achava nenhuma TTF e caía no glifo `.notdef`.

O Xorg já avisava no log, e foi ignorado como ruído:

```
(WW) The directory "/usr/share/fonts/TTF" does not exist.
(WW) The directory "/usr/share/fonts/misc" does not exist.
```

Causa: a `PACKAGES` do Arch não tinha `fontconfig` nem nenhuma fonte. O
Debian/Ubuntu funcionava porque `fonts-dejavu-core` entra por dependência
(`calamares-settings-debian`/`xfonts-base`) — nada lá é declarado de
propósito, o que por si só já era uma bomba de tempo.

Correção: `fontconfig` + `ttf-dejavu` em `PACKAGES`, com teste de
regressão (`test_arch_traz_uma_fonte_para_o_calamares`). Como o Arch usa
`unpackfs` (copia o squashfs inteiro), a correção vale para o live **e**
para o sistema instalado.

**Lições** — duas, e a primeira custou horas:

1. **Diferenciar "tela preta" de "UI sem texto".** Medir a distribuição de
   cores da captura (ou ler a imagem) decide em segundos se o display está
   morto ou se é outro subsistema. O placeholder do QEMU tem assinatura
   própria: preto dominante + cinza `#aaaaaa`.
2. **`blank=4` e `crtc active=0` são sintoma, não causa.** Ambos são o
   estado normal de um fbcon desativado enquanto o Xorg é o master do DRM —
   o Ubuntu no mesmo QEMU mostra exatamente o mesmo estado e funciona.

Também ficou em teste `MODULES=(bochs)` no `mkinitcpio.conf` (o initramfs
padrão do Arch tem `MODULES=()` e o driver de vídeo só carrega depois do
switch-root). É inofensivo e dá framebuffer desde o initramfs, mas **não**
era o remédio para este bug.

Próximos passos: bootar a ISO reconstruída e validar o instalador de ponta a
ponta. Controle útil: a ISO oficial do Arch no mesmo QEMU, para isolar
ambiente × perfil.

Já verificado:

- UUID do ISO (`blkid`) bate com `archisosearchuuid` no menu
- `/boot/<uuid>.uuid` existe na ISO
- `/arch/x86_64/airootfs.sfs` existe
- o initramfs contém `hooks/archiso` (build log confirma todos os hooks)
- `mkinitcpio-archiso` (não `archiso`) é o pacote que fornece os hooks

## UEFI (critério §9.6)

### O Arch boota em UEFI e o wizard aparece

`uefi-test.sh` sobe a ISO em OVMF (`pflash` + VARS cópia gravável). O
serial prova a cadeia inteira: menu do **systemd-boot** ("Minha Distro
Arch 1.0 (UEFI)", contagem de 10s) → kernel → systemd → `login:` →
autologin no tty1 → `Xorg :0 vt1` + `calamares` rodando (`pgrep`), com o
Xorg segurando o `/dev/dri/card0` via mmap (`fuser`).

A captura da tela passou por uma armadilha: o `read` de imagem do harness
servia **arquivo errado por cache** (mostrava um tty onde havia o wizard),
e por isso a conclusão inicial foi "o X roda mas a tela fica no console".
A análise programática com PIL desfez: a assinatura luminosa das capturas
UEFI está a **9.2 de distância** da captura do wizard em BIOS (97% dos
pixels iguais; a diferença se concentra em linhas de texto da página) e a
120+ de qualquer console. **O wizard é renderizado em UEFI.**

### Bug: Debian/Ubuntu não auto-bootavam em UEFI

A ISO Ubuntu em OVMF ficava **parada no menu do GRUB para sempre** — o
serial só recebia linhas do firmware e o kernel nunca subia. Enter no
menu fazia boot normal (o Calamares até rodou, provando que o resto da
cadeia estava bem).

Causa: o template `grub-pc/config.cfg` do live-build **não tem
`set timeout`**, e o `lb config` não expõe opção para isso. O isolinux do
BIOS já tinha `timeout 50` (corrigido na fase 0), mas o caminho EFI
passava pelo GRUB.

Correção: `BOOTLOADER_GRUB_CONFIG_CFG` em `livebuild.py` — cópia do
template do live-build (1:20250505) com `set timeout=5`, escrita em
`config/bootloaders/grub-pc/config.cfg` (o override que o
`binary_grub_cfg` aplica com `cp -af` **tanto para grub-pc quanto para
grub-efi**, já que o `binary_grub-efi` reusa o mesmo script). Sem markers
`@...@`, então os seds do live-build não o afetam. Teste de regressão em
`test_gera_arvore_live_build`.

**Validação**: ISO Ubuntu reconstruída e bootada em UEFI **sem nenhum
Enter** (o script nem tem `keyPress`). As capturas progridem sozinhas —
t8/t15 no menu do GRUB (dist 14.3 da referência do menu parado), t25 já
no wizard (dist 10.2) e t40+ estabilizado (dist 12.5 do wizard em BIOS).
O serial confirma o boot contínuo: `systemd ... Startup finished` →
Calamares escaneando discos. A ISO antiga (sem timeout) ficaria parada
em t8 até o fim.

### Secure Boot: a ISO Ubuntu passa; o par OVMF secboot exige `-machine q35`

Dois achados, um do host e outro nosso:

1. **Host**: `OVMF_CODE.secboot.fd` + `OVMF_VARS.secboot.fd` (Fedora,
   edk2) **não inicializam na máquina `pc` (i440fx, default do QEMU)** —
   nem serial nem display ("Guest has not initialized the display (yet)").
   Com `-machine q35` o mesmo par imprime `BdsDxe:` normalmente. O OVMF
   comum (sem secboot) funciona nas duas máquinas. Teste mínimo
   reproduzido sem mídia alguma: o problema é do firmware, não da ISO.

2. **ISO**: com q35 + secboot, a Ubuntu antiga (sem `set timeout`) fica no
   menu do GRUB, Enter resolve, e a cadeia completa sobe:
   **shim → GRUB → kernel → systemd → Calamares**. Evidência no serial
   (`Calamares::RequirementsChecker` rodando) e na tela (t55/t115 a 12.5
   de distância do wizard em BIOS). O `bootx64.efi` da ISO é shim de
   verdade (strings `rhboot/shim`), porque o `binary_grub-efi` do
   live-build detecta `shim-signed` + `grub-efi-amd64-signed` no chroot —
   ambos estão na nossa `LIVE_PACKAGES`.

O script `df-poc/secureboot-test.sh` já usa `-machine q35`. O Arch não
tem shim assinado nos repos oficiais, então Secure Boot não é esperado
para a ISO Arch (o teste dele deve falhar com "Security Violation").

## Wi-Fi no live (critério §9.6)

QEMU não emula rádio Wi-Fi, então o teste usa **`mac80211_hwsim`** (rádios
virtuais que o kernel já traz) — cobre o stack de software inteiro: driver →
firmware → NetworkManager → scan → associação → tráfego. O firmware dos
rádios reais é verificado à parte (pacotes no squashfs).

Resultado com a ISO Arch (`wifi-test2.sh`):

- `linux-firmware 20261124-1` presente, com `iwlwifi-*` e `rtlwifi/*` em
  `/lib/firmware` (Intel e Realtek cobertos);
- `modprobe mac80211_hwsim` cria `wlan0`/`wlan1`; o NM os enxerga
  (`nmcli device` lista os dois, `WIFI enabled`);
- **AP manual no wlan1** (`10.0.0.1/24`) + **cliente no wlan0**
  (`10.0.0.2/24`): `nmcli connection up` faz scan + handshake e os dois
  ficam `connected`;
- **`ping 10.0.0.1`: 3/3 recebidos, 0% de perda.**

Por que IP manual nos dois lados: o hotspot do NM (`ipv4.method=shared`)
precisa de **dnsmasq**, que não está no live — no Ubuntu porque o build usa
`--no-install-recommends` (o `dnsmasq-base` é só *Recommends* do
network-manager) e no Arch porque pacman não instala recommends. O critério
é conexão **cliente** (firmware + nmtui), que não depende dele; o journal
do NM confirma a causa raiz (`could not start dnsmasq: Could not find
"dnsmasq" binary`). Se quisermos hotspot no live, é `dnsmasq` explícito
nos pacotes da base — decisão para a fase 4.

## apt update/upgrade no sistema instalado (critério §9.6)

Feito no Ubuntu instalado (`ubu-full.qcow2`). O caminho GUI (Konsole via
QMP `sendkey`) **não executou nada** — `history.log` e `term.log` do disco
lidos com `debugfs` não tinham nenhuma entrada de nov/28. A prova final
veio por outro caminho: `qemu-img convert` + `dd` da partição + `debugfs`
para extrair `/boot/vmlinuz-*` e `initrd.img-*`, e depois bootar o próprio
disco com `-kernel`/`-initrd` e `console=ttyS0` — login, sudo e saída do
apt íntegros pelo serial (`apt-serial-test.sh` + `apt-serial-run.py`),
sem OCR e sem sendkey.

**Lições**: (1) GUI automatizada por sendkey é frágil — sempre confirmar
a execução por uma fonte independente (log no disco, serial); (2) `debugfs`
sobre a partição extraída é o jeito rápido de auditar um disco instalado
sem root e sem montar nada.

## Validação E2E da fase 4 (catálogo, Wi-Fi, fallback offline)

O wizard foi dirigido de ponta a ponta em VM, em dois cenários, com o
mesmo driver (`df-poc/e2e-phase4.sh` → `wizard-drive.py`):

```bash
bash e2e-phase4.sh          # com rede
bash e2e-phase4.sh offline  # -nic none
```

Ambas passaram pelas **8 páginas** — welcome → location → keyboard →
partitions → users → desktop → package selection → summary — com os
mesmos md5 por página nos dois cenários (o caminho é determinístico) e
`wizard ok=True`, e terminaram em **100% / Done**.

| | online | offline (`-nic none`) |
|---|---|---|
| `hasInternet` no GlobalStorage | `true` | `false` |
| job `packages` | `apt-get install firefox` / `git`, `Setting up kubuntu-desktop` | `Package installation has been skipped: no internet` |
| `Installation finished` | sim | sim (o install **segue** e chega ao bootloader) |
| disco final | **4559 MiB** | **2768 MiB** |
| boot do disco instalado | `minhadistro login:` | `minhadistro login:` |
| login com o usuário do wizard | `usuario@minhadistro:~$` | `usuario@minhadistro:~$` |

A diferença de ~1,8 GiB entre as colunas é exatamente o perfil do
fallback: sem rede o alvo fica com o base do squashfs, sem o KDE nem os
apps do catálogo — e mesmo assim **boota e loga**.

**Dois bugs que só apareceram em E2E** (nenhum dos dois era coberto pelos
testes de geração):

1. **No Ubuntu/Debian os pacotes nunca eram instalados, nem com rede.**
   O `welcome.conf` só era escrito quando `pkg_manager == "pacman"`,
   então valia o stock do pacote, cujo `check:` não tem `internet` —
   sem ele `GeneralRequirements::checkHasInternet()` não roda e
   `hasInternet` nunca entra no GlobalStorage. E como o
   `skip_if_no_internet` é `not gs.value("hasInternet")`, a chave ausente
   faz o módulo pular **sempre**: o install anterior terminava em
   "Done" com `Package installation has been skipped: no internet` e um
   disco de 2,7 GiB sem desktop. A correção escreve o `welcome.conf` em
   todas as bases (`test_welcome_conf_grava_hasinternet_em_todas_as_bases`).
2. **O modo "offline" do script de VM não era offline.** Sem nenhuma
   opção de rede o QEMU cria uma NIC `e1000` + user-net **por padrão**
   (legado: nenhuma opção = rede padrão) — a "VM offline" saía com
   `10.0.2.15`, baixava do `archive.ubuntu.com` e o teste de fallback
   instalava igual ao online. A prova real é `info network` no monitor
   (`hub0port0: e1000 / hub0port1: type=user`), não o cmdline: lá não
   havia `-netdev` nenhum. Corrigido com `-nic none`, e o driver agora
   **aborta** se o cmdline não tiver `-nic none` no modo offline.

Reproduzir: ISO em `df-poc/ubu-out/`, `bash df-poc/e2e-phase4.sh
[online|offline]`, e o log do Calamares fica em
`/home/user/.cache/calamares/session.log` **do guest** (o `distroforge-session`
usa `sudo -E`, então o `$HOME` preservado é o do `user`, não do root).

## Dirigir o wizard: o mapa completo do input (fase 4)

Para automatizar o Calamares em VM (necessário ao teste do fallback
offline e à validação E2E do install) o input passou por um diagnóstico
longo. **O que resolveu de vez foi o `xdotool` (XTEST)**, que a fase 4
passou a embutir no live (`xdotool` em `LIVE_PACKAGES`/`LIVE_SETUP` nos
dois builders) — antes ele não existia lá e o mapa abaixo refletia isso.

| Caminho | Chega ao Xorg? | Chega ao Calamares? |
|---|---|---|
| `sendkey` (HMP/QEMU) — teclado | sim (xinput test) | só com foco na janela |
| `mouse_move`/`mouse_button` (HMP) | **não** | — |
| RFB (`vncdo move/click`) | não (vmmouse) | — |
| `xdotool` (XTEST) | sim | **sim** ← usado agora |
| `XSendEvent` (libX11) | sim | sim (`xsend.py`, fallback offline) |

Causas achadas ao longo do caminho, da mais grave para a mais sutil:

1. **O driver clicava no botão errado.** O footer tem três botões —
   Back, Next, Cancel — e quem avançava era o do **meio**, não o da
   direita. O mapa exato (OCR, x em 1280x800, footer em y674-690):

   | botão | faixa X | coordenada de clique |
   |---|---|---|
   | Back | x883-960 | `921 682` |
   | **Next** | **x969-1046** | **`1007 682`** |
   | Cancel | x1067-1144 | `1105 682` |

   Clicando em `1105 682` o wizard abria o diálogo *"Cancel Installation?"*
   e o teste concluía "não avançou" — todas as capturas em sequência
   saíam pixel-idênticas porque era sempre a mesma página. Um `Escape`
   de guarda no driver + a coordenada certa resolveram a navegação.
2. **A página de partições tem os radios no topo, e sem eles o Next
   fica desabilitado.** O `ChoicePage` loga
   `No partitioning choice has been made yet` e o footer mostra
   `Back x Cancel` (o `x` é o rótulo apagado do Next). Os radios em
   si ficam logo abaixo do combo de dispositivo — em y150-181 (Erase
   disk) e y202-234 (Manual partitioning); o miolo da página é fundo
   puro, então cliques a partir de y240 caem no vazio e não mudam
   md5 nenhum. Com o clique certo o log vira
   `InstallChoice Config::Erase "erase"` e o Next habilita.
3. **O Calamares precisa rodar como root** para a página de boas-vindas
   passar: sem root os requirements falham (`is not running with
   administrator rights`, `no partitions to install on`) e o wizard
   nem sai do welcome. O ISO usa `sudo -E calamares -d`
   (`/usr/local/bin/distroforge-session`); reiniciando na mão é
   `xhost`/`XAUTHORITY` do display + `sudo`.
4. **O mouse físico do QEMU está morto**: o `info mice` mostra o device
   ativo como `vmmouse (absolute)` com o libinput logando "Step value 0";
   nenhum evento de ponteiro chega ao Xorg (confirmado com `xinput test`
   no device do mouse: 0 bytes). Por isso cliques (HMP e RFB) nunca
   faziam nada — e não era a coordenada.
5. **O foco do Xorg é PointerRoot** (janela sob o ponteiro) e o ponteiro
   fica em (0,0) — fora da janela do wizard (que começa em x=128). Sem
   foco, nem o teclado que chega ao Xorg chega ao Calamares.
6. **O Qt ignora `ButtonPress` sintético sem um `MotionNotify` prévio
   (hover)** — o motivo de o `xsend.py` (fallback offline) carregar os
   dois comandos (`hover` e `click`) e de o driver fazer `mousemove`
   antes de cada `click`.

Ferramentas que se mostraram decisivas (e estão em `df-poc/`):
**OCR no guest** — o host não tem tesseract nem sudo, o guest tem rede;
`sudo -n apt-get install -y tesseract-ocr` uma vez e o `/tmp/upocr.py`
(upload base64 por serial + `tesseract`, md5 conferido nas duas pontas)
lê qualquer página. O `read` de imagem do harness passou a servir o
arquivo certo quando o caminho é novo, o que dispensou o OCR para tela
inteira — mas o TSV (`/tmp/tsv.py`, `left/top/width/height`) continua
sendo o jeito de achar a coordenada exata de um item.

**Lições**: (1) medir com `xinput test` antes de culpar o wizard — o
problema estava abaixo do Xorg; (2) `screendump` e VNC concordam (o
cursor é hardware e não aparece no dump, mas os eventos existem); (3)
conferir o **rótulo** de cada botão por OCR antes de codificar uma
coordenada — a hipótese errada custou horas; (4) o screensaver do X
apaga a tela a cada ~10 min (sem `xset` no live), então o driver
mantém um `wake()` com `mousemove` entre as páginas.
