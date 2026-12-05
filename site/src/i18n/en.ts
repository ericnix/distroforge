/**
 * Inglês — idioma principal e fonte de todas as demais traduções.
 *
 * O objeto é montado a partir de chunks por seção (`en/<area>.ts`) para que
 * cada área possa ser extraída/traduzida sem conflito. O tipo gerado aqui é
 * o contrato dos demais idiomas: `es`/`pt`/`zh` são `Partial<typeof en>`,
 * então uma chave que ainda não existe em algum idioma cai no inglês.
 */
import { hero } from './en/hero';
import { cta } from './en/cta';
import { meta } from './en/meta';
import { chrome } from './en/chrome';
import { sections } from './en/sections';
import { widgets } from './en/widgets';

export const en = {
  ...hero,
  ...cta,
  ...meta,
  ...chrome,
  ...sections,
  ...widgets,
} as const;
