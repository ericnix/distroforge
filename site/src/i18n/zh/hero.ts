/** Hero 区块（页面顶部）的文案。 */
export const hero = {
  'hero.highlight.netinstall': 'Netinstall：只下载桌面和所选应用',
  'hero.highlight.installer':
    'Debian/Ubuntu/Arch 用 Calamares，openSUSE 用 Agama，另带自己的软件目录',
  'hero.highlight.updates': '装好的系统直接通过基础发行版的仓库更新',
  // 标题分三段：中间是渐变高亮，<br> 由布局决定，
  // 每种语言都可以按自己的语序组句。
  'hero.title.pre': '打造你的',
  'hero.title.accent': 'Linux 发行版',
  'hero.title.post': '只需几分钟。',
  'hero.description':
    '带图形界面的构建器：选择基础系统、桌面和程序，' +
    '生成带安装程序的 netinstall ISO。安装时想改什么都能改。',
  'hero.cta.build': '立即构建',
  'hero.cta.installer': '查看安装程序',
  'hero.cta.download': '下载 GUI',
  'hero.cta.download.title':
    '5 步向导在容器里构建 ISO——不用 Python，也不用克隆仓库',
  'hero.download.badge': '最终 ISO',
  'hero.stat.bases': '支持的基础系统',
  'hero.stat.apps': '目录中的应用',
  'hero.stat.perIso': '每个 ISO',
  'hero.stat.license': '许可证',
  // 示例终端里属于“句子”而非命令的行。
  'hero.terminal.profileCreated': '✓ 已生成配置 · 基础 debian 13 (trixie)',
  'hero.terminal.squashfs': '→ 正在生成 squashfs…',
} as const;
