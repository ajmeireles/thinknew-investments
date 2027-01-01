export function filterInstruments<T extends Record<string, string>>(instruments: readonly T[], query: string): T[] {
  const normalized = query.trim().toLowerCase();
  return instruments.filter(instrument => Object.values(instrument).some(value => value.toLowerCase().includes(normalized)));
}
