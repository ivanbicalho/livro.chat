// UI strings per language. Add a new language by adding a new key.
const STRINGS = {
  "pt-br": {
    locale: "pt_BR",
    languageName: "Português Brasil",
    oldTestament: "Antigo Testamento",
    newTestament: "Novo Testamento",
    back: "← Voltar",
    chapter: "Capítulo",
    chapters: "Capítulos",
    previous: "← Anterior",
    next: "Próximo →",
    verseAbbr: "v.",
    language: "Idioma",
    version: "Versão",
    siteDescription:
      "A Bíblia em formato de conversa. Gratuita para sempre, sem anúncios, sem truques.",
    credits: "Texto bíblico: {version}.",
    sourceCode: "Código aberto no GitHub",
  },
};

export function t(lang) {
  const strings = STRINGS[lang];
  if (!strings) throw new Error(`Missing UI strings for language "${lang}"`);
  return strings;
}
