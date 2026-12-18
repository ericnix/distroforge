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

Reproduzir:

```bash
distroforge init --base fedora --desktop kde --apps firefox,git \
  --name "Minha Distro" --out perfil.yaml
distroforge build perfil.yaml --out out
bash df-poc/uefi-bootcheck.sh out/minha-distro-1.0-amd64.iso
```

Testes: `tests/test_fedora.py` (10 testes) + a inversão do tripwire
`test_base_fedora_ainda_sem_adapter` → `test_base_fedora_tem_adapter`.

## O que ainda falta

* **E2E de instalação** (o maior pedaço): o `uefi-bootcheck.sh` prova que
  o kickstart carrega, mas não instala. Instalar exige dirigir a TUI do
  Anaconda pela serial (`inst.text`) — selecionar o disco e a senha —, o
  equivalente ao driver do Calamares da fase 4. Estimativa da pesquisa:
  4–6 dias, incluindo a variante UEFI e a asserção no sistema instalado
  (`/etc/distroforge-release`, `rpm -q plasma-workspace`).
* **`status: soon` → `stable`**: só depois do E2E acima. Hoje o card do
  Fedora não aparece no site (o `CatalogTable` lista só `stable`).
* **Catálogo: cinnamon/mate/lxqt e sway/i3 no Fedora** — o comps do F45
  tem os environments (`cinnamon-desktop-environment`,
  `mate-desktop-environment`, `lxqt-desktop-environment`,
  `sway-desktop-environment`, `i3-desktop-environment`), mas as chaves
  `pkgs.fodora` ainda não foram escritas; sem elas esses itens seguem
  indisponíveis na base (é o comportamento testado por
  `test_desktop_indisponivel_na_base`).
* **Addon do Anaconda** (fase "depois addon" do `PLAN.md` §10): um spoke
  de seleção de apps como o `netinstall` do Calamares, embarcado via
  `mkksiso -u updates.img`. Sem ele os apps ficam fixos no kickstart — o
  usuário não troca na hora de instalar, diferente das outras quatro bases.
