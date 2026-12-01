// Single entry point for reading book/chapter data from the public/api backend.
// Both language and bible version are part of the API path.
const manifestCache: Record<string, Promise<Manifest>> = {};

type Manifest = Record<string, string>;

// The manifest is only generated at build time (see scripts/generate-manifest.mjs),
// so production fetches use its content hash while dev falls back to a per-run timestamp.
const DEV_VERSION = String(Date.now());

function loadManifest(base: string): Promise<Manifest> {
  if (!manifestCache[base]) {
    manifestCache[base] = fetch(`${base}/manifest.json`)
      .then((res) => (res.ok ? (res.json() as Promise<Manifest>) : {}))
      .catch(() => ({}));
  }
  return manifestCache[base];
}

async function fetchJson<T>(
  base: string,
  path: string,
  versionKey: string,
): Promise<T> {
  const version = import.meta.env.DEV
    ? DEV_VERSION
    : (await loadManifest(base))[versionKey];
  const url = `${base}/${path}${version ? `?v=${version}` : ""}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json() as Promise<T>;
}

export function getInit<T>(language: string): Promise<T> {
  return fetchJson<T>(`/api/${language}`, "init.json", "init");
}

export function getChapter<T>(
  language: string,
  version: string,
  book: string,
  chapter: number | string,
): Promise<T> {
  return fetchJson<T>(
    `/api/${language}/${version}`,
    `${book}/${chapter}.json`,
    `${book}-${chapter}`,
  );
}
