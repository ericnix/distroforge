/**
 * 首页正文各区块的文案。
 *
 * 与 `en/sections.ts` 逐键对应，供 `zh.ts` 组合成完整字典；
 * 缺键时会回落到英文（见 `i18n/index.ts`）。
 */
export const sections = {
  // ── HowItWorks.astro ──────────────────────────────────────────────
  'how.eyebrow': '架构',
  'how.title': '两个彼此独立的维度。',
  'how.description':
    '构建 ISO 和呈现安装选项是两码事。把它们搅在一起，这类项目就会失控——' +
    '在这里，新增一个基础系统只需要一个构建器和一个适配器。',
  'how.step.1.title': '选择',
  'how.step.1.text':
    '基础系统、桌面或 WM、程序和品牌标识。目录知道每个发行版上' +
    '每个软件包的名称。',
  'how.step.2.title': '生成配置',
  'how.step.2.text':
    '一份中立的 profile.yaml。它是界面与构建后端之间唯一的契约。',
  'how.step.3.title': '构建 ISO',
  'how.step.3.text':
    '构建在所选基础系统的 podman 容器里运行，不会污染你的本机系统。',
  'how.diagram.profile': '中立配置',
  'how.diagram.builder.title': '基础构建器',
  'how.diagram.builder.caption': '组装 live ISO',
  'how.diagram.installer.title': '安装程序适配器',
  'how.diagram.installer.caption': '把配置翻译成实际安装',
  // 安装程序一列：其余是纯名称，保持原样。
  'how.installer.calamares': 'Calamares',
  'how.installer.anaconda': 'Anaconda + kickstart',
  'how.installer.agama': 'Agama（JSON 配置）',
  'how.cli.title': '不用 GUI 也能构建',

  // ── BackendMatrix.astro ───────────────────────────────────────────
  'matrix.eyebrow': '后端',
  'matrix.title': '每个基础系统，各得其所。',
  // 含 <code class="kbd">，模板通过 set:html 应用。
  'matrix.description':
    '构建在基础系统自身的容器中进行。Debian 和 Ubuntu 共用 ' +
    '<code class="kbd">live-build</code>；Arch 使用 ' +
    '<code class="kbd">archiso</code>。',
  'matrix.chip': '5 个基础中 3 个已进 MVP',
  'matrix.th.base': '基础系统',
  'matrix.th.builder': '构建器',
  'matrix.th.installer': '安装程序',
  'matrix.th.netinstall': 'Netinstall',
  'matrix.th.status': '状态',
  // 目录派生的取值，保持技术写法。
  'matrix.netinstall.calamares': 'packagechooser + netinstall',
  'matrix.netinstall.anaconda': 'kickstart %packages',
  'matrix.netinstall.agama': 'JSON 配置（Agama）',
  'matrix.status.planned': '计划中',
  'matrix.footnote':
    'Fedora 和 openSUSE 不使用 Calamares：它们自带 Anaconda（部分 kickstart）' +
    '和 Agama（JSON 配置），排在更晚的阶段。',

  // ── CatalogTable.astro ────────────────────────────────────────────
  'catalog.eyebrow': '目录',
  'catalog.title': '同一个桌面，五个名字。',
  'catalog.description':
    '目录把每项功能对应到各个发行版上正确的软件包。它是项目最有价值的资产——' +
    '也是应用和本站唯一的数据来源。',
  'catalog.heading.desktops': '完整桌面环境',
  'catalog.heading.wms': '窗口管理器',
  // 应用总数的插值，数值来自 catalog.json。
  'catalog.heading.apps': '应用（{count}）',
  'catalog.th.desktop': '桌面',
  'catalog.th.download': '下载 · Debian',
  'catalog.badge.extraRepo': '额外源',
  // 含 <code class="kbd">，模板通过 set:html 应用。
  'catalog.footer':
    '各基础系统的软件包与体积见 ' +
    '<code class="kbd">catalog/desktops.yaml</code>、' +
    '<code class="kbd">wms.yaml</code> 和 ' +
    '<code class="kbd">apps.yaml</code>。',

  // ── Roadmap.astro ─────────────────────────────────────────────────
  'roadmap.eyebrow': '路线图',
  'roadmap.title': '约 6 周，从 PoC 到 ISO。',
  'roadmap.description':
    '四个基础系统实现真正的 netinstall：Debian、Ubuntu、Arch 和 openSUSE。' +
    '剩下的是 Fedora——它会带着自己的安装程序到来。',
  'roadmap.chip': '工作量估算',
  // 带阶段编号的插值。
  'roadmap.phase.label': '阶段 {n}',
  // 状态的可见文案。组件内部的状态键保持不变。
  'roadmap.status.next': '即将开始',
  'roadmap.status.inProgress': '进行中',
  'roadmap.status.done': '已完成',
  'roadmap.status.planned': '计划中',
  'roadmap.p0.title': '概念验证',
  'roadmap.p0.text':
    '最小化的 Debian + Calamares + netinstall，在虚拟机里装上 KDE。' +
    '这是阻塞项：它不落地，其他一切都不存在。',
  'roadmap.p0.effort': '3–5 天',
  'roadmap.p1.title': '核心 + CLI',
  'roadmap.p1.text':
    'Pydantic 配置、目录和编排器。distroforge build profile.yaml ' +
    '生成 ISO。',
  'roadmap.p1.effort': '1 周',
  'roadmap.p2.title': 'PySide6 界面',
  'roadmap.p2.text': '4 步向导、实时构建日志，以及一个在 QEMU 中试用 ISO 的按钮。',
  'roadmap.p2.effort': '1–2 周',
  'roadmap.p3.title': 'Arch + Ubuntu',
  'roadmap.p3.text':
    'archiso 构建器和 Arch 适配器。Ubuntu 借助 live-build 顺带支持。',
  'roadmap.p3.effort': '1–2 周',
  'roadmap.p4.title': '目录扩充',
  'roadmap.p4.text':
    '6 个桌面、5 个 WM、约 40 个应用、live 会话中的 Wi-Fi 步骤，' +
    '以及最小化的离线回退方案。',
  'roadmap.p4.effort': '1–2 周',
  'roadmap.p5.title': 'openSUSE',
  'roadmap.p5.text':
    'kiwi 构建器和 Agama 适配器：配置变成 JSON，安装程序本身不动。',
  'roadmap.p5.effort': '2–3 周',
  'roadmap.p6.title': 'Fedora',
  'roadmap.p6.text':
    'lorax 构建器、交互式 kickstart，以及（仅在必要时）一个 Anaconda 插件。',
  'roadmap.p6.effort': '3–4 周',

  // ── Faq.astro ─────────────────────────────────────────────────────
  'faq.eyebrow': 'FAQ',
  'faq.title': '直截了当的问题。',
  'faq.item1.q': '这能做出真正的 Linux 发行版吗？',
  'faq.item1.a':
    '它做的是带安装程序的重制版：装好的系统用基础发行版的仓库' +
    '（Debian、Ubuntu、Arch 或 openSUSE）更新。拥有自己的仓库、GPG 密钥' +
    '和软件包流水线是另一个需要数月的项目。',
  'faq.item2.q': '安装需要联网吗？',
  'faq.item2.a':
    '需要，netinstall 模式下 ISO 只带最小基础系统和安装程序，桌面与程序' +
    '在安装过程中下载（1.5–3 GB）。没有网络时，借助离线回退方案，' +
    'ISO 仍能装出一个可用的最小系统。',
  'faq.item3.q': '构建需要多少磁盘空间和内存？',
  'faq.item3.a':
    '每次构建约需 15–25 GB 磁盘空间和 4–8 GB 内存。构建在特权 podman ' +
    '容器中运行，因为它需要 loop 设备和挂载。',
  'faq.item4.q': '开启 Secure Boot 还能用吗？',
  'faq.item4.a':
    'Debian 和 Ubuntu 使用签名 shim，开启 Secure Boot 也能启动 ISO。' +
    '在 Arch 上需要关闭 Secure Boot 或配置 sbctl——方案里有说明。',
  'faq.item5.q': '为什么 Debian、Ubuntu 和 Arch 用 Calamares？',
  'faq.item5.a':
    '因为这些基础系统的 live 镜像本来就用它（Debian live、Ubuntu 各风味版、' +
    'EndeavourOS/Manjaro）。Fedora 用 Anaconda，openSUSE 用 Agama：' +
    '在那里强推 Calamares 等于重写它们的安装程序。',
  'faq.item6.q': '能以 Ubuntu 为基础、把发行版也叫作 Ubuntu 吗？',
  'faq.item6.a':
    '不行。Ubuntu 的品牌政策很严，禁止使用其名称和 logo。Debian 宽松一些，' +
    '但仍要求名称有区别并注明出处。DistroForge 的品牌自带独立名称。',
  'faq.item7.q': '许可证是什么？',
  'faq.item7.a':
    '代码和本站采用 GPL-3.0-or-later。生成的发行版遵循所选基础系统' +
    '和所装软件包各自的许可证。',
} as const;
