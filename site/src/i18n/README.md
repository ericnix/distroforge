# Internacionalização

Inglês é o **idioma principal**: é ele que mora em `/`, é a fonte de todas
as demais traduções e é o fallback — uma chave que ainda não exista num
idioma cai no inglês, nunca na chave crua.

| Idioma | Rótulo | Rota |
|---|---|---|
| `en` | English | `/` |
| `es` | Español | `/es/` |
| `pt` | Português | `/pt/` |
| `zh` | 中文 | `/zh/` |

## Como funciona

- `src/i18n/index.ts` é a API: `t(lang, 'chave')`, `tf(lang, 'chave', {var})`
  para texto com interpolação, `pathFor(lang)` para a rota.
- Cada idioma mora num arquivo (`en.ts`, `es.ts`…), e cada idioma é montado
  a partir de **chunks por seção** (`en/hero.ts`, `en/sections.ts`…) para que
  áreas diferentes possam ser extraídas e traduzidas sem conflito.
- `en.ts` define o tipo: os demais são `Partial<typeof en>`, então o
  compilador avisa se uma chave existir em inglês e não em outro idioma… mas
  **não** obriga preencher — o fallback cobre.

## Convenção de chaves

`<área>.<seção>.<elemento>`, em inglês, pontilhado:

```
hero.title.pre          → “Monte sua”
roadmap.p2.text         → texto da fase 2
footer.project.repo     → rótulo do link “Repository”
header.nav.build        → item de navegação “Montar”
```

Áreas em uso: `hero`, `cta`, `meta`, `header`, `theme`, `footer`, `how`,
`matrix`, `catalog`, `roadmap`, `faq`, `mock`, `config`, `notfound`.

## O que NÃO se traduz

Nomes próprios (DistroForge, Debian, KDE, Calamares, Agama), nomes de
pacote e de tecnologia, IDs do catálogo (`kde`, `tumbleweed`), comandos de
shell, URLs, classes CSS, `aria-*` que são identificador e não texto.

## Adicionando um texto

1. Escreva a string em **inglês** no chunk da área (`en/<área>.ts`).
2. No componente, declare `interface Props { lang: Lang }` e use
   `{t(lang, 'chave')}`.
3. Passe o `lang` de quem renderiza (o `pages/index.astro` passa para todos
   os componentes; os `.astro` recebem via props, os `.svelte` também).
4. Texto com marcação: `set:html={t(lang, 'chave')}` no Astro,
   `{@html t(lang, 'chave')}` no Svelte.
5. Adicione a mesma chave nos outros três idiomas — ou deixe para o
   tradutor, sabendo que a página daquele idioma fica em inglês nessa parte
   até ele chegar.
