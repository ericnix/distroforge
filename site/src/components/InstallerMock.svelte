<script lang="ts">
  import { HTML_LANG, t, tf, type Lang } from '../i18n';

  // Svelte 5 (runes): `export let` é erro de compilação em modo runes — a prop vem de $props().
  let { lang = 'en' }: { lang?: Lang } = $props();

  const screens = [
    { key: 'welcome', label: 'mock.screen.welcome' },
    { key: 'locale', label: 'mock.screen.locale' },
    { key: 'disk', label: 'mock.screen.disk' },
    { key: 'user', label: 'mock.screen.user' },
    { key: 'desktop', label: 'mock.screen.desktop' },
    { key: 'apps', label: 'mock.screen.programs' },
    { key: 'progress', label: 'mock.screen.install' },
    { key: 'done', label: 'mock.screen.done' },
  ] as const;

  // Tamanho em MB para o formato localizar o decimal: '1,8 GB' fixo ficaria
  // com vírgula em inglês.
  const desktopOptions = [
    { id: 'kde', label: 'KDE Plasma', sizeMb: 1843 },
    { id: 'gnome', label: 'GNOME', sizeMb: 1638 },
    { id: 'xfce', label: 'XFCE', sizeMb: 700 },
    { id: 'hypr', label: 'Hyprland', sizeMb: 420 },
  ];

  const appOptions = [
    { id: 'firefox', label: 'Firefox', sizeMb: 210 },
    { id: 'libreoffice', label: 'LibreOffice', sizeMb: 480 },
    { id: 'vlc', label: 'VLC', sizeMb: 95 },
    { id: 'git', label: 'Git', sizeMb: 45 },
    { id: 'steam', label: 'Steam', sizeMb: 380 },
  ];

  function fmt(mb: number): string {
    if (mb >= 1024) {
      return `${new Intl.NumberFormat(HTML_LANG[lang], {
        minimumFractionDigits: 1,
        maximumFractionDigits: 1,
      }).format(mb / 1024)} GB`;
    }
    return `${Math.round(mb)} MB`;
  }

  let index = $state(0);
  let desktop = $state('kde');
  let checkedApps = $state(['firefox', 'libreoffice', 'vlc', 'git']);

  const screen = $derived(screens[index]);
  const progress = $derived(Math.round(((index + 1) / screens.length) * 100));
  const isLast = $derived(index === screens.length - 1);

  function next() {
    if (isLast) index = 0;
    else index += 1;
  }

  function toggleApp(id: string) {
    checkedApps = checkedApps.includes(id)
      ? checkedApps.filter((item) => item !== id)
      : [...checkedApps, id];
  }
</script>

<section id="instalador" class="page scroll-mt-24 py-20">
  <div class="max-w-2xl">
    <p class="eyebrow">{t(lang, 'mock.preview.eyebrow')}</p>
    <h2 class="h2 mt-2">{t(lang, 'mock.preview.title')}</h2>
    <p class="muted mt-2 text-sm leading-relaxed">
      {t(lang, 'mock.preview.description')}
    </p>
  </div>

  <div
    class="mt-8 overflow-hidden rounded-xl border border-ink-600 bg-ink-950 shadow-2xl shadow-black/50"
  >
    <!-- Barra de título -->
    <div class="flex items-center gap-3 border-b border-ink-700 bg-ink-900 px-4 py-2.5">
      <div class="flex gap-1.5" aria-hidden="true">
        <span class="size-2.5 rounded-full bg-rose-400/80"></span>
        <span class="size-2.5 rounded-full bg-amber-400/80"></span>
        <span class="size-2.5 rounded-full bg-mint-400/80"></span>
      </div>
      <p class="truncate font-mono text-[11px] text-fog-500">
        {t(lang, 'mock.window.title')}
      </p>
      <span class="ml-auto rounded border border-amber-400/30 px-1.5 py-0.5 text-[9px] font-semibold uppercase tracking-wider text-amber-400">
        {t(lang, 'mock.window.badge')}
      </span>
    </div>

    <div class="flex min-h-[27rem]">
      <!-- Passos -->
      <nav class="hidden w-48 shrink-0 border-r border-ink-800 bg-ink-900/50 p-3 sm:block" aria-label={t(lang, 'mock.nav.aria')}>
        <ol class="space-y-0.5">
          {#each screens as item, i}
            <li>
              <button
                type="button"
                onclick={() => (index = i)}
                aria-current={i === index ? 'step' : undefined}
                class="flex w-full items-center gap-2 rounded-md px-2.5 py-1.5 text-left text-[12px] transition-colors {i ===
                index
                  ? 'bg-brand-500/10 font-medium text-fg'
                  : i < index
                    ? 'text-fog-500 hover:bg-ink-800'
                    : 'text-fog-500 hover:bg-ink-800'}"
              >
                <span
                  class="grid size-4 shrink-0 place-items-center rounded-full text-[9px] {i === index
                    ? 'bg-brand-500 text-ink-950'
                    : i < index
                      ? 'bg-mint-400/20 text-mint-400'
                      : 'bg-ink-700 text-fog-500'}"
                >
                  {#if i < index}
                    <svg viewBox="0 0 16 16" class="size-2.5" fill="none" stroke="currentColor"
                      stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <path d="M3 8.5l3 3 7-7" />
                    </svg>
                  {:else}
                    {i + 1}
                  {/if}
                </span>
                {t(lang, item.label)}
              </button>
            </li>
          {/each}
        </ol>
      </nav>

      <!-- Conteúdo -->
      <div class="flex min-w-0 flex-1 flex-col">
        <div class="flex-1 p-5 sm:p-7">
          {#if screen.key === 'welcome'}
            <h3 class="text-lg font-bold text-fg">{t(lang, 'mock.welcome.title')}</h3>
            <p class="mt-2 max-w-md text-sm leading-relaxed text-fog-400">
              {t(lang, 'mock.welcome.body')}
            </p>
            <div class="mt-6 grid max-w-md grid-cols-3 gap-2">
              {#each [
                [t(lang, 'mock.welcome.k.base'), 'Debian 13'],
                [t(lang, 'mock.welcome.k.desktop'), 'KDE Plasma'],
                [t(lang, 'mock.welcome.k.download'), fmt(2662)],
              ] as [k, v]}
                <div class="rounded-lg border border-ink-700 bg-ink-900 px-3 py-2.5">
                  <p class="text-[9px] font-semibold uppercase tracking-wider text-fog-500">{k}</p>
                  <p class="mt-0.5 text-xs font-medium text-fog-200">{v}</p>
                </div>
              {/each}
            </div>
            <p class="mt-6 text-xs text-fog-500">{t(lang, 'mock.welcome.time')}</p>
          {:else if screen.key === 'locale'}
            <h3 class="text-lg font-bold text-fg">{t(lang, 'mock.locale.title')}</h3>
            <div class="mt-5 max-w-sm space-y-3">
              {#each [
                [t(lang, 'mock.locale.k.lang'), t(lang, 'mock.locale.langValue')],
                [t(lang, 'mock.locale.k.keyboard'), 'ABNT2'],
                [t(lang, 'mock.locale.k.timezone'), 'America/Sao_Paulo'],
              ] as [k, v]}
                <label class="block">
                  <span class="text-[11px] font-medium text-fog-500">{k}</span>
                  <span class="mt-1 flex items-center justify-between rounded-lg border border-ink-600 bg-ink-900 px-3 py-2 text-sm text-fog-200">
                    {v}
                    <svg viewBox="0 0 16 16" class="size-3 text-fog-500" fill="none" stroke="currentColor"
                      stroke-width="2" stroke-linecap="round" aria-hidden="true">
                      <path d="M4 6l4 4 4-4" />
                    </svg>
                  </span>
                </label>
              {/each}
            </div>
          {:else if screen.key === 'disk'}
            <h3 class="text-lg font-bold text-fg">{t(lang, 'mock.disk.title')}</h3>
            <p class="mt-1 text-xs text-fog-500">{t(lang, 'mock.disk.hint')}</p>

            <div class="mt-5 rounded-lg border border-ink-600 bg-ink-900 p-3.5">
              <div class="flex items-center justify-between text-xs">
                <span class="font-mono text-fog-200">/dev/nvme0n1</span>
                <span class="text-fog-500">512 GB</span>
              </div>
              <div class="mt-2.5 flex h-7 overflow-hidden rounded-md border border-ink-700" aria-hidden="true">
                <span class="grid w-[14%] place-items-center bg-ink-600 text-[9px] text-fog-300">EFI</span>
                <span class="grid w-[12%] place-items-center bg-brand-600/70 text-[9px] text-fg">swap</span>
                <span class="grid flex-1 place-items-center bg-brand-500/40 text-[9px] text-brand-100">
                  {t(lang, 'mock.disk.root')}
                </span>
              </div>
            </div>

            <div class="mt-4 space-y-2">
              <div class="flex items-center gap-2.5 rounded-lg border border-brand-500/60 bg-brand-500/10 px-3 py-2.5">
                <span class="grid size-4 place-items-center rounded-full border-2 border-brand-400">
                  <span class="size-1.5 rounded-full bg-brand-400"></span>
                </span>
                <span class="text-sm text-fog-100">{t(lang, 'mock.disk.erase')}</span>
              </div>
              <div class="flex items-center gap-2.5 rounded-lg border border-ink-700 px-3 py-2.5">
                <span class="size-4 rounded-full border-2 border-ink-600"></span>
                <span class="text-sm text-fog-400">{t(lang, 'mock.disk.manual')}</span>
              </div>
            </div>
          {:else if screen.key === 'user'}
            <h3 class="text-lg font-bold text-fg">{t(lang, 'mock.user.title')}</h3>
            <div class="mt-5 flex max-w-sm flex-col gap-3">
              <div class="flex items-center gap-3">
                <span class="grid size-11 place-items-center rounded-full bg-gradient-to-br from-brand-400 to-brand-600 text-sm font-bold text-ink-950">{t(lang, 'mock.user.avatar')}</span>
                <div class="text-xs text-fog-500">{t(lang, 'mock.user.avatarNote')}</div>
              </div>
              {#each [
                [t(lang, 'mock.user.k.fullName'), t(lang, 'mock.user.v.fullName')],
                [t(lang, 'mock.user.k.username'), t(lang, 'mock.user.v.username')],
                [t(lang, 'mock.user.k.password'), '••••••••'],
              ] as [k, v]}
                <label class="block">
                  <span class="text-[11px] font-medium text-fog-500">{k}</span>
                  <span class="mt-1 block rounded-lg border border-ink-600 bg-ink-900 px-3 py-2 font-mono text-sm text-fog-200">{v}</span>
                </label>
              {/each}
              <label class="flex items-center gap-2 text-xs text-fog-400">
                <span class="grid size-3.5 place-items-center rounded border border-brand-400 bg-brand-500">
                  <svg viewBox="0 0 16 16" class="size-2.5 text-ink-950" fill="none" stroke="currentColor"
                    stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <path d="M3 8.5l3 3 7-7" />
                  </svg>
                </span>
                {t(lang, 'mock.user.autoLogin')}
              </label>
            </div>
          {:else if screen.key === 'desktop'}
            <h3 class="text-lg font-bold text-fg">{t(lang, 'mock.desktop.title')}</h3>
            <p class="mt-1 text-xs text-fog-500">{t(lang, 'mock.desktop.hint')}</p>
            <div class="mt-4 grid gap-2 sm:grid-cols-2">
              {#each desktopOptions as option}
                <button
                  type="button"
                  onclick={() => (desktop = option.id)}
                  aria-pressed={desktop === option.id}
                  class="rounded-lg border p-3 text-left transition-colors {desktop === option.id
                    ? 'border-brand-500/70 bg-brand-500/10'
                    : 'border-ink-700 bg-ink-900 hover:border-ink-600'}"
                >
                  <span class="flex items-center justify-between">
                    <span class="text-sm font-medium text-fog-100">{option.label}</span>
                    <span class="font-mono text-[10px] text-fog-500">{fmt(option.sizeMb)}</span>
                  </span>
                  <span class="mt-1 block text-[11px] text-fog-500">
                    {desktop === option.id
                      ? t(lang, 'mock.desktop.selected')
                      : t(lang, 'mock.desktop.choose')}
                  </span>
                </button>
              {/each}
            </div>
          {:else if screen.key === 'apps'}
            <h3 class="text-lg font-bold text-fg">{t(lang, 'mock.apps.title')}</h3>
            <p class="mt-1 text-xs text-fog-500">{t(lang, 'mock.apps.hint')}</p>
            <div class="mt-4 max-w-md space-y-1">
              {#each appOptions as app}
                <label class="flex cursor-pointer items-center gap-3 rounded-md px-2 py-2 hover:bg-ink-900">
                  <span
                    class="grid size-4 place-items-center rounded border {checkedApps.includes(app.id)
                      ? 'border-brand-400 bg-brand-500'
                      : 'border-ink-600 bg-ink-900'}"
                  >
                    {#if checkedApps.includes(app.id)}
                      <svg viewBox="0 0 16 16" class="size-2.5 text-ink-950" fill="none" stroke="currentColor"
                        stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                        <path d="M3 8.5l3 3 7-7" />
                      </svg>
                    {/if}
                  </span>
                  <input
                    type="checkbox"
                    class="sr-only"
                    checked={checkedApps.includes(app.id)}
                    onchange={() => toggleApp(app.id)}
                  />
                  <span class="flex-1 text-sm text-fog-200">{app.label}</span>
                  <span class="font-mono text-[10px] text-fog-500">{fmt(app.sizeMb)}</span>
                </label>
              {/each}
            </div>
            <p class="mt-3 text-[11px] text-fog-500">
              {tf(lang, 'mock.apps.selectedLine', { count: checkedApps.length })}
            </p>
          {:else if screen.key === 'progress'}
            <h3 class="text-lg font-bold text-fg">{t(lang, 'mock.progress.title')}</h3>
            <div class="mt-5 max-w-md">
              <div class="flex items-baseline justify-between text-xs">
                <span class="text-fog-400">{t(lang, 'mock.progress.downloading')}</span>
                <span class="font-mono text-brand-300">68%</span>
              </div>
              <div class="mt-2 h-2 overflow-hidden rounded-full bg-ink-800">
                <div class="h-full w-[68%] rounded-full bg-gradient-to-r from-brand-500 to-brand-400"></div>
              </div>
              <div class="mt-4 space-y-1 rounded-lg border border-ink-700 bg-ink-950 p-3 font-mono text-[10.5px] leading-relaxed text-fog-500">
                <p><span class="text-mint-400">✓</span> {t(lang, 'mock.log.partition')}</p>
                <p><span class="text-mint-400">✓</span> {t(lang, 'mock.log.extract')}</p>
                <p><span class="text-mint-400">✓</span> {t(lang, 'mock.log.kernel')}</p>
                <p><span class="text-brand-400">→</span> {t(lang, 'mock.log.plasma')}</p>
                <p class="text-fog-600">→ {t(lang, 'mock.log.network')}</p>
              </div>
            </div>
          {:else}
            <div class="flex max-w-md flex-col items-start">
              <span class="grid size-12 place-items-center rounded-full bg-mint-400/15">
                <svg viewBox="0 0 24 24" class="size-6 text-mint-400" fill="none" stroke="currentColor"
                  stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d="M20 6L9 17l-5-5" />
                </svg>
              </span>
              <h3 class="mt-4 text-lg font-bold text-fg">{t(lang, 'mock.done.title')}</h3>
              <p class="mt-2 text-sm leading-relaxed text-fog-400">
                {t(lang, 'mock.done.body')}
              </p>
              <button type="button" class="btn-primary mt-5" onclick={() => (index = 0)}>
                {t(lang, 'mock.done.restart')}
              </button>
            </div>
          {/if}
        </div>

        <!-- Rodapé do instalador -->
        <div class="flex items-center justify-between gap-3 border-t border-ink-800 bg-ink-900/60 px-4 py-3">
          <button
            type="button"
            class="btn-quiet !px-3 !py-1.5 text-xs"
            onclick={() => (index = Math.max(0, index - 1))}
            disabled={index === 0}
          >
            {t(lang, 'mock.action.back')}
          </button>

          <div class="flex items-center gap-3">
            <div class="hidden items-center gap-2 sm:flex" aria-hidden="true">
              <div class="h-1 w-24 overflow-hidden rounded-full bg-ink-800">
                <div class="h-full rounded-full bg-brand-500 transition-[width] duration-300" style={`width:${progress}%`}></div>
              </div>
              <span class="font-mono text-[10px] text-fog-500">{progress}%</span>
            </div>
            <button type="button" class="btn-primary !px-4 !py-1.5 text-xs" onclick={next}>
              {isLast
                ? t(lang, 'mock.action.restart')
                : index === screens.length - 2
                  ? t(lang, 'mock.action.install')
                  : t(lang, 'mock.action.next')}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>

  <p class="mt-3 text-xs text-fog-500">
    {t(lang, 'mock.footer.note')}
  </p>
</section>
