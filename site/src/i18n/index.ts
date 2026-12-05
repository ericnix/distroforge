/**
 * Internacionalização do site.
 *
 * Inglês é o idioma principal: é ele que mora em `/`, é a fonte de todas as
 * demais traduções e é o fallback — se uma chave faltar num idioma, cai no
 * inglês em vez de mostrar a chave crua.
 *
 * Idiomas ficam em rotas (`/`, `/pt/`, `/es/`, `/zh/`) e não num toggle de
 * cliente: a página é gerada estática com o texto certo, não pisca do
 * idioma errado para o certo e o buscador vê o conteúdo no idioma da URL.
 */
import { en } from './en';
import { es } from './es';
import { pt } from './pt';
import { zh } from './zh';

export const LANGS = ['en', 'es', 'pt', 'zh'] as const;
export type Lang = (typeof LANGS)[number];

/** Idioma principal — o de `/` e o que serve de base para as traduções. */
export const DEFAULT_LANG: Lang = 'en';

/** Rótulo exibido no seletor, no próprio idioma (não traduzido). */
export const NATIVE_NAME: Record<Lang, string> = {
  en: 'English',
  es: 'Español',
  pt: 'Português',
  zh: '中文',
};

/** Código BCP-47 para o atributo `<html lang>`. */
export const HTML_LANG: Record<Lang, string> = {
  en: 'en',
  es: 'es',
  pt: 'pt-BR',
  zh: 'zh-Hans',
};

type Dict = typeof en;
export type Key = keyof Dict;

const DICTS: Record<Lang, Partial<Dict>> = { en, es, pt, zh };

/** Rota do idioma: o principal vive na raiz, os demais no próprio código. */
export function pathFor(lang: Lang): string {
  return lang === DEFAULT_LANG ? '/' : `/${lang}/`;
}

/** Traduz `key`. Falta a chave? Devolve a inglesa — nunca a chave crua. */
export function t(lang: Lang, key: Key): string {
  const dict = DICTS[lang];
  const value = dict[key];
  if (typeof value === 'string') return value;
  return en[key] as string;
}

/** Mesmo comportamento do `t`, mas com interpolação `{nome}` no texto. */
export function tf(lang: Lang, key: Key, vars: Record<string, string | number>): string {
  return t(lang, key).replace(/\{(\w+)\}/g, (whole, name) =>
    name in vars ? String(vars[name]) : whole,
  );
}

export function isLang(value: string | undefined): value is Lang {
  return !!value && (LANGS as readonly string[]).includes(value);
}
