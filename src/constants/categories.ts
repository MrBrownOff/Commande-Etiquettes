import labelFormats from 'virtual:label-formats';

// Noms de sous-catégories (voir LabelItem.category dans store.ts) partagés entre
// Sidebar (filtrage des sous-menus) et printerExport (format d'impression cible) :
// centralisés ici pour qu'un utilitaire non-UI (printerExport.ts) n'ait pas à
// dépendre d'un composant React (Sidebar.tsx).
export const PEUPLIER_CATEGORY = 'Produits en peuplier';
export const SIZE_2X225_CATEGORY = '2 x 2,25';
export const SIZE_2X325_CATEGORY = '2 x 3,25';

// Format d'impression cible (pouce) par sous-catégorie de dimension : remplace le
// format fixe par défaut des étiquettes (2 x 3,25 po, voir KIND_CONFIG dans
// printerExport.ts) pour les items tagués avec l'une de ces catégories.
export const LABEL_SIZE_BY_CATEGORY: Record<string, { widthIn: number; heightIn: number }> = {
  [SIZE_2X225_CATEGORY]: { widthIn: 2, heightIn: 2.25 },
  [SIZE_2X325_CATEGORY]: { widthIn: 2, heightIn: 3.25 },
};

// Suffixe de format ajouté aux références d'étiquettes (ex. "BM0961325_3-25") : il sert à
// retrouver les fichiers (public/labels*/<référence>.*) mais n'a pas à être montré à l'écran.
const LABEL_SIZE_SUFFIX_RE = /_(2|3)-25$/;

// Nom d'étiquette à afficher : la référence sans son suffixe _2-25 / _3-25.
// Affichage seulement : la référence réelle (fichiers, Firestore, PDF, CSV) reste intacte.
export const getDisplayReference = (reference: string): string =>
  reference.replace(LABEL_SIZE_SUFFIX_RE, '');

// Libellé de format selon le dossier de public/labels*/ où la référence est rangée (module
// virtuel de vite-plugin-label-formats.ts). Le dossier fait foi : scripts/check_label_formats.py
// vérifie qu'il correspond à la TrimBox des PDF.
const FORMAT_LABEL_BY_FOLDER: Record<string, string> = {
  '2_25': `${SIZE_2X225_CATEGORY} po`,
  '3_25': `${SIZE_2X325_CATEGORY} po`,
};

// Libellé de format d'une étiquette, par ordre de priorité : le dossier de format où se
// trouve son fichier, puis la sous-catégorie de dimension détectée dans le PDF, puis le
// suffixe de la référence. undefined si aucun des trois ne renseigne le format.
export const getLabelSizeLabel = (reference: string, category?: string): string | undefined => {
  const folder = labelFormats[reference];
  if (folder && FORMAT_LABEL_BY_FOLDER[folder]) return FORMAT_LABEL_BY_FOLDER[folder];
  if (category && LABEL_SIZE_BY_CATEGORY[category]) return `${category} po`;
  const match = reference.match(LABEL_SIZE_SUFFIX_RE);
  if (match?.[1] === '2') return `${SIZE_2X225_CATEGORY} po`;
  if (match?.[1] === '3') return `${SIZE_2X325_CATEGORY} po`;
  return undefined;
};
