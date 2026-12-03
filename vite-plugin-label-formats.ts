import { readdirSync } from 'node:fs';
import { join, parse } from 'node:path';

// Module virtuel "virtual:label-formats" : associe chaque référence d'étiquette au dossier
// de format dans lequel son fichier est rangé (public/labels et public/labels-pdf).
//   { "BC0961322_2-25": "2_25", "MJ0961263": "3_25", ... }
// Le dossier fait foi du format : aucune liste à maintenir, un fichier rangé dans le bon
// dossier est reconnu au prochain démarrage ou build. Le script
// scripts/check_label_formats.py vérifie que chaque dossier correspond bien à la
// TrimBox des PDF qu'il contient.
//
// Ordre de priorité identique à src/utils/assetPaths.ts : 3_25 puis 2_25.
const FORMAT_FOLDERS = ['3_25', '2_25'] as const;
const ASSET_FOLDERS = ['labels', 'labels-pdf'] as const;
const MODULE_ID = 'virtual:label-formats';
const RESOLVED_ID = `\0${MODULE_ID}`;

const buildMap = (publicDir: string): Record<string, string> => {
  const map: Record<string, string> = {};
  for (const format of FORMAT_FOLDERS) {
    for (const asset of ASSET_FOLDERS) {
      let names: string[] = [];
      try {
        names = readdirSync(join(publicDir, asset, format));
      } catch {
        continue; // dossier absent
      }
      for (const name of names) {
        const { name: reference, ext } = parse(name);
        if (!['.jpg', '.pdf'].includes(ext.toLowerCase())) continue;
        if (!(reference in map)) map[reference] = format; // le premier format gagne
      }
    }
  }
  return map;
};

export const labelFormatsPlugin = () => {
  let publicDir = 'public';
  return {
    name: 'label-formats',
    configResolved(config: { publicDir: string }) {
      publicDir = config.publicDir;
    },
    resolveId(id: string) {
      return id === MODULE_ID ? RESOLVED_ID : undefined;
    },
    load(id: string) {
      return id === RESOLVED_ID ? `export default ${JSON.stringify(buildMap(publicDir))};` : undefined;
    },
  };
};
