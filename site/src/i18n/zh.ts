// 简体中文翻译。按区块拆成 chunks（`zh/<área>.ts`），与 `en/` 一一对应。
// 缺键时回落到英文（ver index.ts）。
import { hero } from './zh/hero';
import { cta } from './zh/cta';
import { meta } from './zh/meta';
import { chrome } from './zh/chrome';
import { sections } from './zh/sections';
import { widgets } from './zh/widgets';

export const zh = {
  ...hero,
  ...cta,
  ...meta,
  ...chrome,
  ...sections,
  ...widgets,
} as const;
