// Money as WoW shows it: gold, silver and copper, each a number and its coin (100 copper a silver, 100 silver a gold).
/** `c` copper as coins: only the coins it has (none at all: 0 copper). Give `have`, the money you have, for a price:
 *  it's drawn red when you can't afford it, as WoW's (Steve 2026-12-18). */
export function money(c: number, have?: number): string {
  const short = have !== undefined && have < c;
  c = Math.max(0, Math.floor(c));
  const g = Math.floor(c / 10000), s = Math.floor(c / 100) % 100, k = c % 100;
  const coin = (n: number, cls: string) => `<b>${n}</b><i class="${cls}"></i>`;
  return `<span class="money${short ? ' short' : ''}">${g ? coin(g, 'cg') : ''}${s ? coin(s, 'cs') : ''}${k || (!g && !s) ? coin(k, 'cc') : ''}</span>`;
}
/** The same in words, for labels: "1 gold 20 silver". */
export function moneyWords(c: number): string {
  const g = Math.floor(c / 10000), s = Math.floor(c / 100) % 100, k = c % 100;
  return [g && `${g} gold`, s && `${s} silver`, (k || (!g && !s)) && `${k} copper`].filter(Boolean).join(' ');
}
