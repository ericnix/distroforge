// Tradução de en.ts. Chaves ausentes caem no inglês (ver index.ts).
import { hero } from './pt/hero';
import { cta } from './pt/cta';
import { meta } from './pt/meta';
import { chrome } from './pt/chrome';
import { sections } from './pt/sections';
import { widgets } from './pt/widgets';

export const pt = { ...hero, ...cta, ...meta, ...chrome, ...sections, ...widgets } as const;
