// The date where you are. toISOString() gives the UTC date, which is still yesterday in India until 05:30.
export function localDay(value: Date = new Date()) {
  const two = (n: number) => String(n).padStart(2, "0");
  return `${value.getFullYear()}-${two(value.getMonth() + 1)}-${two(value.getDate())}`;
}

export function toDate(value: string) {
  return value.length === 10 ? new Date(`${value}T12:00:00`) : new Date(value);
}

export function dateLabel(value: string) {
  return new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric" }).format(toDate(value));
}

/** Whole calendar days between that day and today, as your calendar shows them. */
export function daysSince(value: string) {
  const day = (d: Date) => Date.UTC(d.getFullYear(), d.getMonth(), d.getDate());
  return Math.round((day(new Date()) - day(toDate(value))) / 86_400_000);
}
