/** 界面框架（chrome）文案——页头、页脚和主题切换。 */
export const chrome = {
  // ── 页头 ──────────────────────────────────────────────────────────────
  'header.brand.home': '{name} — 首页',
  'header.nav.sections': '页面分区',
  'header.nav.build': '构建',
  'header.nav.installer': '安装程序',
  'header.nav.howItWorks': '工作原理',
  'header.nav.catalog': '目录',
  'header.nav.roadmap': '路线图',

  // ── 主题切换 ──────────────────────────────────────────────────────────
  'theme.group.label': '页面主题',
  'theme.mode.light': '浅色主题',
  'theme.mode.dark': '深色主题',
  'theme.mode.system': '跟随系统主题',

  // ── 页脚 ──────────────────────────────────────────────────────────────
  'footer.about.description':
    'Linux 发行版构建器：选择基础系统、桌面和应用，生成带安装程序的 ' +
    'netinstall ISO。装好的系统通过基础发行版自身的仓库更新。',
  'footer.about.disclaimer':
    '与 Debian、Ubuntu、Arch、Fedora、openSUSE 均无隶属关系。' +
    '相关名称与商标归各自的所有者所有。',
  'footer.nav.heading': '导航',
  'footer.nav.build': '构建发行版',
  'footer.nav.installer': '安装程序预览',
  'footer.nav.howItWorks': '工作原理',
  'footer.nav.catalog': '目录',
  'footer.nav.roadmap': '路线图',
  'footer.nav.faq': 'FAQ',
  'footer.project.heading': '项目',
  'footer.project.repo': '代码仓库',
  'footer.project.docs': '文档',
  'footer.project.issues': '问题',
  'footer.project.license': 'GPL-3.0 许可证',
  'footer.legal.copyright': '© {year} {name} — 基于 {license} 的自由软件。',
  'footer.legal.builtWith': '使用 Astro + Svelte + Tailwind 构建',
  'header.lang.label': '语言',
  'header.lang.current': '语言：{name}',
} as const;
