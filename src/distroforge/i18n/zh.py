"""Textos em chinês (simplificado)."""

from __future__ import annotations

STRINGS: dict[str, str] = {
    # ------------------------------------------------------------------- cli
    # unidades (fmt_mb)
    "cli.units.gb": "{value} GB",
    "cli.units.mb": "{value} MB",

    # rótulos da coluna esquerda (plan, init, validate, generate, build)
    "cli.row.base": "基础",
    "cli.row.builder": "构建器",
    "cli.row.installer": "安装器",
    "cli.row.distro": "发行版",
    "cli.row.arch": "架构",
    "cli.row.desktop": "桌面",
    "cli.row.apps": "应用",
    "cli.row.packages": "软件包",
    "cli.row.iso": "ISO",
    "cli.row.download": "下载",
    "cli.row.disk": "磁盘占用",
    "cli.row.files": "文件",
    "cli.row.overlay": "overlay",
    "cli.row.log": "日志",

    # plano
    "cli.plan.apps_selected": "已选 {count} 个",
    "cli.plan.none": "无",

    # distroforge init
    "cli.init.desktop_unavailable": "{base} 上没有桌面 '{desktop}'（可用：{available}）",
    "cli.init.exists": "{path} 已存在；使用 --force 覆盖",
    "cli.init.created": "配置文件已创建：{path}",
    "cli.init.next_step": "\n  下一步：distroforge plan {path}",
    "cli.init.default_name": "MyDistro",

    # distroforge validate
    "cli.validate.valid": "配置文件有效：{name}",

    # distroforge generate
    "cli.generate.tree": "构建树已生成：{path}",

    # distroforge build
    "cli.build.dry_run": "试运行（dry-run）：未启动任何容器",
    "cli.build.iso_done": "ISO 已生成：{path}",

    # distroforge gui
    "cli.gui.no_pyside6": "错误：未安装 PySide6；请执行 pip install 'distroforge[gui]'",

    # distroforge catalog
    "cli.catalog.title": "目录",
    "cli.catalog.iso_size": "ISO ~{size}",
    "cli.catalog.desktops": "桌面与窗口管理器",
    "cli.catalog.apps_available": "{count} 个可用应用",

    # parser / ajuda dos comandos
    "cli.parser.description": "Linux 发行版构建器：中立配置文件、构建器与安装器。",
    "cli.cmd.init.help": "从目录创建 profile.yaml",
    "cli.cmd.init.desktop_help": "桌面或窗口管理器的 ID",
    "cli.cmd.init.apps_help": "逗号分隔的列表（默认：推荐）",
    "cli.cmd.init.variant_help": "基础代号（默认：取自目录）",
    "cli.cmd.validate.help": "校验配置文件",
    "cli.cmd.plan.help": "显示将要构建的内容",
    "cli.cmd.generate.help": "写入构建树但不编译 ISO",
    "cli.cmd.build.help": "生成构建树并编译 ISO",
    "cli.cmd.build.dry_run_help": "仅显示命令而不执行",
    "cli.cmd.gui.help": "打开图形界面",
    "cli.cmd.catalog.help": "列出基础、桌面和应用",
    "cli.cmd.catalog.base_help": "查看某个基础的详情",

    # erros do main()
    "cli.error_prefix": "错误：",
    "cli.fail_prefix": "失败：",
    "cli.interrupted": "\n已中断",

    # ------------------------------------------------------------------- gui
    # passos do assistente (nome + descrição do cabeçalho)
    "gui.steps.base": "基础",
    "gui.steps.base.desc": "发行版继承软件包和更新的来源。",
    "gui.steps.desktop": "桌面",
    "gui.steps.desktop.desc": "最终用户看到的图形环境。",
    "gui.steps.programs": "程序",
    "gui.steps.programs.desc": "安装过程中从软件仓库下载的应用。",
    "gui.steps.customize": "自定义",
    "gui.steps.customize.desc": "发行版的名称、版本和颜色。",
    "gui.steps.build": "构建",
    "gui.steps.build.desc": "摘要、容器构建与 QEMU 测试。",

    # barra lateral
    "gui.sidebar.subtitle": "发行版构建器",
    "gui.sidebar.phase": "阶段 2 · GUI",

    # navegação
    "gui.nav.back": "上一步",
    "gui.nav.next": "下一步",
    "gui.nav.go_to_build": "前往构建",

    # estado padrão
    "gui.state.default_name": "我的发行版",
    "gui.state.fallback_name": "MyDistro",

    # caixas de diálogo
    "gui.dialog.invalid_profile": "配置文件无效",
    "gui.dialog.build_failed": "构建失败",

    # página da base
    "gui.base.hint": "基础决定 ISO 使用的软件包、构建器和安装器。",
    "gui.base.soon": "即将推出",
    "gui.base.meta": "{release} · {manager} · ISO ≈ {iso}",

    # página de desktop
    "gui.desktop.hint": "完整环境或窗口管理器——列表随基础而变化。",
    "gui.desktop.group_full": "完整图形环境",
    "gui.desktop.group_wm": "窗口管理器（其余自行搭配）",

    # página de apps
    "gui.apps.recommended": "推荐",
    "gui.apps.clear": "清空",
    "gui.apps.count": "已选 {count} 个",

    # página de personalização
    "gui.details.name": "发行版名称",
    "gui.details.version": "版本",
    "gui.details.color": "强调色",
    "gui.details.preview": "主机名：{hostname}\nISO：{iso}",

    # painel de resumo
    "gui.summary.title": "摘要",
    "gui.summary.iso": "ISO",
    "gui.summary.download": "下载",
    "gui.summary.disk": "磁盘占用",
    "gui.summary.base": "基础",
    "gui.summary.desktop": "桌面",
    "gui.summary.apps": "应用",
    "gui.summary.hostname": "主机名：{hostname}",

    # página de build
    "gui.build.ready": "准备就绪",
    "gui.build.review_hint": "查看摘要，然后点击“构建 ISO”。",
    "gui.build.log_placeholder": "构建日志将显示在这里。",
    "gui.build.button": "构建 ISO",
    "gui.build.qemu_button": "在 QEMU 中测试",
    "gui.build.open_button": "打开文件夹",
    "gui.build.running_title": "正在构建…",
    "gui.build.running_status": "构建在容器中运行，需要几分钟。",
    "gui.build.done_title": "ISO 已就绪",
    "gui.build.failed_title": "构建失败",

    # unidades (fmt_mb da GUI)
    "gui.units.gb": "{value} GB",
    "gui.units.mb": "{value} MB",

    # ----------------------------------------------------------------- build
    "build.worker.no_iso": "构建结束，但未生成 ISO",

    # ------------------------------------------------------------------ qemu
    "qemu.not_found": "找不到 {binary}；请安装 QEMU",

    # ------------------------------------------------------------ orchestrator
    # builder/instalador pedido pelo catálogo e ainda sem adapter
    "orchestrator.error.unimplemented": (
        "{base}：{missing} 尚未实现。"
        "构建器：{builders}。安装器：{installers}"
    ),
    "orchestrator.missing.builder": "构建器 '{name}'",
    "orchestrator.missing.installer": "安装器 '{name}'",
    "orchestrator.missing.join": " 和 ",

    # avisos do plano (Plan.warnings)
    "orchestrator.warn.unstable": "'{base}' 在目录中尚未稳定",
    "orchestrator.warn.offline": "install_mode=offline 尚未实现；生成的构建为网络安装",
    "orchestrator.warn.arch_untested": "架构 '{arch}' 未经验证（仅支持 amd64）",
    "orchestrator.warn.ubuntu_poc": "从 Debian 容器构建 Ubuntu 尚未通过 PoC 验证",
    "orchestrator.warn.opensuse_offline_iso": "openSUSE：offline_fallback=minimal 使用 Tumbleweed 离线安装 ISO（约 4.5 GiB）；无网络时只能安装 medium 缓存中已有的软件包",
    "orchestrator.warn.wm": "'{desktop}' 是窗口管理器；live 会话仍仅为安装器启动 openbox",
    "orchestrator.warn.external_apps": "需要第三方仓库的应用：{apps}",
    "orchestrator.warn.no_apps": "除桌面外未选择任何应用",

    # falhas de generate/build
    "orchestrator.error.workdir_exists": "{path} 已存在；使用 --force 替换",
    "orchestrator.error.build_failed": "构建失败，错误码 {code}；日志见 {log}",
    "orchestrator.error.no_iso": "构建结束但未生成 ISO；日志见 {log}",

    # ---------------------------------------------------------------- profile
    "profile.error.invalid_base": "无效的基础 '{value}'（可选：{options}）",
    "profile.error.invalid_arch": "无效的架构 '{value}'（可选：{options}）",
    "profile.error.invalid_install_mode": "无效的 install_mode '{value}'（可选：{options}）",
    "profile.error.invalid_fallback": "无效的 offline_fallback '{value}'（可选：{options}）",
    "profile.error.invalid_color": "无效的 branding 颜色 '{value}'（应为 #rrggbb）",
    "profile.error.invalid_hostname": "无效的主机名 '{value}'",
    "profile.error.empty_desktop": "desktop 不能为空",
    "profile.error.not_a_map": "配置文件必须是 YAML 映射",
    "profile.error.meta_branding_maps": "'meta' 和 'branding' 必须是映射",
    "profile.error.apps_not_a_list": "'apps_default' 必须是列表",
    "profile.error.not_found": "找不到配置文件：{file}",
    "profile.error.invalid_yaml": "{file} 中的 YAML 无效：{error}",
    "profile.error.empty": "配置文件为空：{file}",
    # nome/hostname de fallback viram identificador localizado (slug)
    "profile.default_name": "MyDistro",
    "profile.slug_fallback": "mydistro",

    # ---------------------------------------------------------------- catalog
    "catalog.error.env_no_bases": "DISTROFORGE_CATALOG 中没有 bases.yaml：{root}",
    "catalog.error.not_found": "找不到目录（已查找 catalog/bases.yaml）；请在仓库内运行或设置 DISTROFORGE_CATALOG",
    "catalog.error.missing_file": "缺少目录文件：{path}",
    "catalog.error.invalid_yaml": "{path} 中的 YAML 无效：{error}",
    "catalog.error.not_a_map": "{path} 应包含 YAML 映射",
    "catalog.error.base_missing_field": "基础缺少必填字段：{error}",
    "catalog.error.item_missing_id": "目录中的 {kind} 没有 'id'",
    "catalog.error.unknown_base": "目录中不存在基础 '{base}'（可用：{available}）",
    "catalog.error.desktop_unavailable": "{base} 上没有 '{desktop}'（可用：{available}）",
    "catalog.error.unknown_apps": "未知应用：{apps}",
    "catalog.error.unavailable_apps": "{base} 上不可用的应用：{apps}",
    "catalog.error.list_required": "{filename}：'{key}' 必须是列表",
    # validação do catálogo carregado (Catalog._validate)
    "catalog.validate.invalid": "目录无效：\n  - {problems}",
    "catalog.validate.unknown_base": "{kind}/{id}：未知基础 '{base}'",
    "catalog.validate.no_packages": "{kind}/{id}：所有基础都没有软件包",
    "catalog.validate.unknown_category": "app/{id}：未知分类 '{category}'",
    "catalog.validate.duplicate_id": "目录中存在重复的 id：'{id}'",
    # rótulo de lista vazia nas mensagens de erro
    "catalog.none": "无",

    # --------------------------------------------------------------- container
    "container.error.no_runtime": "找不到 podman（或 docker）；请安装其中之一以运行构建",
    "container.error.remove_denied": "没有权限删除 {path}，且 podman/docker 不可用",
    "container.error.remove_failed": "无法删除 {path}：{stderr}",
    "container.error.exec_failed": "无法执行 {command}：{error}",

    # ------------------------------------------------------------------ gui
    "gui.lang.tooltip": "语言",

    # --------------------------------------------------------------- builders
    "builders.kiwi.missing_autoinst": "openSUSE 安装器未将 {name} 写入 overlay",
    "builders.lorax.missing_kickstart": "Anaconda 安装器未将 {name} 写入 overlay",
    "builders.lorax.missing_addon": "源码树中缺少 addon {name}",
}
