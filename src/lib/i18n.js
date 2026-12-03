// UI strings per language. Add a new language by adding a new key.
// Strings with {placeholders} are filled in with fill().
const STRINGS = {
  "pt-br": {
    locale: "pt_BR",
    languageName: "Português Brasil",
    tagline: "A Bíblia em formato de conversa",
    siteDescription:
      "A Bíblia em formato de conversa. Gratuita para sempre, sem anúncios, sem truques.",
    welcomeText:
      "Leia as Escrituras como uma conversa: a narração e as falas de cada personagem aparecem como mensagens.",
    oldTestament: "Antigo Testamento",
    newTestament: "Novo Testamento",
    books: "Livros",
    back: "Voltar",
    home: "Início",
    chapter: "Capítulo",
    chapters: "Capítulos",
    chapterCount: "{n} capítulos",
    chapterCountOne: "1 capítulo",
    verseCount: "{n} versículos",
    chooseChapter: "Escolha o capítulo",
    chooseVerse: "Escolha o versículo",
    fromStart: "Ler desde o início",
    backToChapters: "Voltar aos capítulos",
    allBooks: "Todos os livros",
    previous: "Anterior",
    next: "Próximo",
    nextChapter: "Próximo capítulo",
    previousChapter: "Capítulo anterior",
    endOfChapter: "Fim de {ref}",
    verse: "Versículo",
    startReading: "Começar a ler",
    continueReading: "Continuar lendo",
    lastRead: "Parou em {ref}",
    lastReadShort: "Cap. {n}",
    searchPlaceholder: "Buscar livro ou referência (ex.: Jo 3:16)",
    searchLabel: "Buscar livro ou referência",
    goTo: "Ir para {ref}",
    noResults: "Nenhum livro encontrado.",
    settings: "Ajustes de leitura",
    textSize: "Tamanho do texto",
    smaller: "Diminuir texto",
    larger: "Aumentar texto",
    theme: "Tema",
    themeAuto: "Automático",
    themeLight: "Claro",
    themeDark: "Escuro",
    close: "Fechar",
    language: "Idioma",
    version: "Versão",
    copy: "Copiar",
    share: "Compartilhar",
    copied: "Copiado!",
    clearSelection: "Limpar seleção",
    tapHint: "Toque em uma mensagem para copiar ou compartilhar o versículo.",
    gotIt: "Entendi",
    skipToContent: "Pular para o conteúdo",
    credits: "Texto bíblico: {version}.",
    freeForever: "Gratuito para sempre, sem anúncios, sem cadastro.",
    sourceCode: "Código aberto no GitHub",
  },
};

export function t(lang) {
  const strings = STRINGS[lang];
  if (!strings) throw new Error(`Missing UI strings for language "${lang}"`);
  return strings;
}

// Replace {name} placeholders: fill("Fim de {ref}", { ref: "João 3" }).
export function fill(template, values) {
  return template.replace(/\{(\w+)\}/g, (_, key) => String(values[key] ?? ""));
}
