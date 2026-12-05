// Tradução de en.ts. Chaves ausentes caem no inglês (ver index.ts).
import { hero } from './es/hero';
import { cta } from './es/cta';
import { meta } from './es/meta';
import { chrome } from './es/chrome';
import { sections } from './es/sections';
import { widgets } from './es/widgets';

export const es = {
  ...hero,
  ...cta,
  ...meta,
  ...chrome,
  ...sections,
  ...widgets,
} as const;
