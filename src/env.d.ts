declare const __BUILT_AT__: string;
declare module '*.md?raw' { const text: string; export default text; }
declare module 'virtual:asset-hashes' { const hashes: Record<string, string>; export default hashes; }
