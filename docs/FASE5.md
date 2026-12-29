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

## `offline_fallback` no openSUSE (fase 5)

O Calamares tem `skip_if_no_internet`; o **Agama não** — sem um
repositório acessível o install falha no meio. E a ISO que a fase 5 usava
(`agama-installer`, 877 MiB) não tem repositório nenhum: a raiz dela é só
`.SIGNATURE`, `BOOT` e `EFI`. Ou seja, `offline_fallback: minimal` (o
default) estaria mentindo nesta base.

### As três opções pesquisadas

| | o que é | verificação | veredito |
|---|---|---|---|
| **1. ISO offline do Tumbleweed** | trocar a URL da ISO base por `TW-offline-installer-x86_64.iso` quando `minimal` | URL direta no ar (4.830.789.632 bytes = 4,5 GiB), **é do Agama** e **traz o repositório em `/install`** (4.469 pacotes) | **adotada** |
| **2. `software.extraRepositories` apontando para o medium** | apontar um repositório que já esteja na ISO | a ISO net **não tem** `.rpm` nenhum (só `BOOT`/`EFI`) — não há o que apontar. Embutir o repo no nosso remaster seria baixar ~4,4 GB de RPMs + `createrepo_c` + chaves no build: a opção 1, só que pior e mais frágil | descartada |
| **3. só um aviso no `plan`** | declarar que o fallback não se aplica a openSUSE | honesto, mas abriria mão do requisito sem necessidade — a opção 1 existe e é o caminho que a própria openSUSE publica | adotada **como complemento**: o `plan` avisa que o cache do medium é subconjunto |

### O que foi verificado (com fonte)

* **A ISO offline existe e é baixável por URL direta** —
  `https://download.opensuse.org/tumbleweed/iso/TW-offline-installer-x86_64.iso`
  (`Content-Length: 4830789632`, `Last-Modified: 2026-12-17`), listada em
  `https://download.opensuse.org/tumbleweed/iso/`. Não achei nenhuma
  evidência de que ela **não** possa ser baixada por URL — ao contrário.
* **É do Agama, não do YaST**: o anúncio oficial
  (https://news.opensuse.org/2026/11/09/agama-is-coming-to-tw) diz
  *"Two Agama images are available to test. An offline installer with a
  pre-filled package cache … can install Tumbleweed without a network
  connection"*; e o `grub.cfg` da ISO começa com
  `# Agama generated grub2 config file`.
* **O `grub.cfg` dela é byte a byte o da ISO net** (mesmo md5
  `856430045ac19589…`), então o remaster funciona **sem mudança nenhuma**
  no `build.sh`: `set default=0` (o sed do default por título),
  `set timeout=60` (o sed que injeta `live_options`), nenhuma ocorrência
  de `inst.auto=` e `${live_options}` nas entradas `linux`.
* **Ela tem repositório no medium**: `/INSTALL/REPODATA/REPOMD.XML`
  (`<distro …>openSUSE Tumbleweed offline installer 20261216</distro>`)
  com 4.469 pacotes no `primary.xml.zst` — conferidos `patterns-kde-kde`,
  `plasma6-desktop`, `MozillaFirefox` e `git`, exatamente o que o perfil do
  E2E pede.
* **O Agama o acha sozinho**: `LIVE_REPO_DIR = "run/initramfs/live/install"`
  e o alias `Installation` (`rust/agama-software/src/service.rs`); o
  `build_repositories` (`rust/agama-software/src/model/state.rs`) mantém os
  repositórios do produto **só se acessíveis** — sem rede sobra o do
  medium, com rede os dois se somam (há teste
  `test_adds_reachable_product_repositories_when_installation_media_present`).
* **`extraRepositories` existe mesmo** como chave do perfil
  (https://agama-project.github.io/docs/user/reference/profile/software),
  mas sem `.rpm` no medium não serve para nada — é o item 2 da tabela.

### Como ficou

```python
# builders/kiwi.py
def base_iso_url(profile): # minimal → OFFLINE_ISO_URL, none → BASE_ISO_URL
```

* `minimal` → `TW-offline-installer-x86_64.iso` (4,5 GiB): sem rede o
  install sai do cache do medium e **não aborta**;
* `none` → `agama-installer.x86_64-openSUSE.iso` (877 MiB): sem rede o
  install falha com erro visível, como o contrato manda;
* cache **por ISO** (`agama-installer.iso` / `TW-offline-installer.iso`):
  o `build.sh` baixa uma vez e reusa, então sem nomes distintos trocar de
  `offline_fallback` reaproveitaria a ISO errada;
* `plan` avisa
  (`orchestrator.warn.opensuse_offline_iso`) porque o cache é
  **subconjunto**: dos 46 pacotes openSUSE citados no catálogo, 10 estão
  na ISO (`MozillaFirefox`, `git`, `libreoffice`, `gimp`, `vlc`,
  `inkscape`, `flatpak` e os patterns `kde`/`gnome`/`xfce`);
  `chromium`, `mpv`, `htop`, `MozillaThunderbird`, `kdenlive`… não. Com
  rede os repositórios do produto completam; sem rede esses apps falham.

### Como validar

```bash
# 1. perfil (init não tem flag de fallback: o default `minimal` vai no yaml)
distroforge init --base opensuse --desktop kde --apps firefox,git \
  --name "Minha Distro SUSE" --out opensuse.yaml
# 2. gera (minimal é o default → a ISO offline entra no build.sh)
distroforge build opensuse.yaml --out out --force
grep TW-offline-installer out/minha-distro-suse/build.sh   # esperado
# 3. unitários (incluem os 6 testes novos de offline_fallback)
.venv/bin/pytest tests/test_opensuse.py
# 4. E2E com rede — o mesmo da fase 5
bash df-poc/suse-e2e.sh out/minha-distro-suse-1.0-x86_64.iso
# 5. E2E SEM rede — prova o contrato do `minimal` (ver seção abaixo)
bash df-poc/suse-e2e.sh out/minha-distro-suse-1.0-x86_64.iso 11 4445 offline
```

O primeiro build baixa 4,5 GiB (cache em
`~/.cache/distroforge/opensuse/TW-offline-installer.iso`) e a ISO gerada
sai com ~4,5 GiB.

### A ISO offline não boota em UEFI (bug do El Torito hidden)

A primeira ISO offline gerada **passou em BIOS e falhou em UEFI**: o
firmware saía com `BdsDxe: failed to load Boot0002 … No bootable option`.
Causa: a imagem EFI do El Torito nas ISOs da openSUSE é uma **partição
GPT escondida**, não um arquivo no ISO9660 (o `xorriso -report_el_torito`
mostra a entrada `2 UEFI` mas **sem** `img path`). O
`-boot_image any replay` só consegue reabilitá-la quando ela é a
**última** partição do disco — que é o caso da ISO *net* do Agama (aí o
remaster da fase 5 funcionou sem nada). Na ISO *offline* ela vem **antes**
da área de dados, o replay a descarta com

```
SORRY : Cannot enable EL Torito boot image #2 because it is not a data file
```

e a ISO gerada sai com **só a entrada BIOS** — o guard novo no `build.sh`
(`[[ "$EL_TORITO" != *UEFI* ]]`) pega exatamente isso.

O arranjo no `build.sh` (sem `loop device`, que o container rootless não
tem):

1. tenta o `replay` normal;
2. se a ISO gerada saiu sem a imagem UEFI, **materializa a ESP** com `dd`
   direto da partição (offset = LBA do El Torito × 4, porque o El Torito
   mede em blocos de 2048 e o `dd` em setores de 512) e refaz com
   `-boot_image any efi_path=/boot/x86_64/loader/efiboot.img` — o mesmo
   mecanismo do `mkksiso` do lorax, só que com `dd` no lugar do
   `mkefiboot` (que exige `losetup`, i.e. root + loop);
3. o `SORRY 32` da mensagem acima é o **único** tolerado (função
   `falha_grave`): ele é corrigido pelo `eﬁ_path` no passo 2. Qualquer
   outro código ou mensagem aborta com o log do xorriso;
4. guard final: a ISO precisa ter **as duas** entradas El Torito (BIOS e
   UEFI), senão o build falha.

Validado: build real com `offline_fallback: minimal`, ISO de 4,5 GiB com
4882 arquivos (4880 da base + `efiboot.img` + `autoinst.json`), as duas
entradas El Torito com `img path`, e boot em UEFI até o Agama Web Server
subir com `inst.auto=file://…/autoinst.json`, `console=ttyS0,115200` e
`live.password=distroforge` no `Command line` do kernel. Reproduzir:
`bash df-poc/uefi-bootcheck.sh out/minha-distro-suse-1.0-x86_64.iso`.
Teste de regressão: `test_build_sh_trata_efi_hidden_da_iso_offline`.

**O que ainda falta para fechar o requisito**: provar o caminho **sem
rede**. `df-poc/suse-e2e.sh` sobe o QEMU com `-netdev user` fixo — não tem
modo `offline`, diferente do `e2e-phase4.sh offline` da fase 4, que usa
`-nic none` e **aborta** se a NIC aparecer no cmdline. Sem `-nic none` o
teste não prova nada (foi exatamente o bug da fase 4: a "VM offline" saía
com `10.0.2.15`). O ajuste é um `NET=(...)` como o do
`ubu-wizard-vm.sh:31`, mais a checagem do `-nic none`.

### E2E sem rede — o contrato do `minimal` provado

O `suse-e2e.sh` ganhou o quarto argumento `online|offline` (o mesmo
padrão do `e2e-phase4.sh` da fase 4). No modo `offline` a NIC some por
`-nic none` — **não** basta omitir o `-netdev`: sem nenhuma opção de rede
o QEMU cria uma e1000 + user-net por padrão e a VM sairia com
`10.0.2.15`, instalando igual ao online (foi exatamente o bug da fase 4).
O script confere a flag no cmdline do QEMU antes de seguir.

```bash
bash df-poc/suse-e2e.sh out/minha-distro-suse-1.0-x86_64.iso 11 4445 offline
#   rede: -nic none confirmado no cmdline do QEMU
```

Evidência colhida na live e no sistema instalado:

| etapa | resultado |
|---|---|
| `ip -br a` na live | **só `lo`** — nenhuma NIC existe, não é só "sem rota" |
| `agama status` | **`The installation finished successfully.`** |
| pacotes | `MozillaFirefox-162.0` · `plasma6-desktop-6.8.4` · `patterns-kde-kde-20260830` · `git-2.56.1` (2173 pacotes) |
| repositórios | **`1 \| Installation \| dvd:/install`** — o medium local é a fonte; os `cdn.opensuse.org` vêm com o produto e ficam inalcançáveis sem rede |
| boot do instalado | `minha-distro-suse login:` → `usuario@minha-distro-suse:~>` |
| sistema | `PRETTY_NAME="openSUSE Tumbleweed"` |

Ou seja: sem rede **nenhuma** a instalação completa, com o desktop e os
apps do perfil, saindo do repositório embutido no medium — que é
exatamente o que `offline_fallback: minimal` promete. O Agama não tem
`skip_if_no_internet`; o que faz isso funcionar é a ISO offline com
`/install` (ver seção acima).

Reproduzir: `bash df-poc/suse-installed-boot.sh` para subir só o disco
instalado (a VM com ISO sai sozinha por `-no-reboot`).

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

* ~~`offline_fallback` **sem rede**~~ — **fechado**: o `suse-e2e.sh` ganhou
  o modo `offline` (`-nic none` + guarda no cmdline) e o E2E rodou até o
  fim (ver seção `E2E sem rede`): install completo com os pacotes do
  perfil saindo de `dvd:/install`, sem NIC nenhuma.
* Fedora (fase 6): `lorax` + kickstart/Anaconda **fechado no adapter**
  (ver `docs/FASE6.md`); falta o **E2E de instalação** (dirigir o TUI do
  Anaconda pela serial) e depois `status: soon → stable`.
