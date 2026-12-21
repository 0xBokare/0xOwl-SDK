function object(value: unknown): Record<string, unknown> {
  if (value === null || typeof value !== "object" || Array.isArray(value))
    throw new TypeError("Expected a report object");
  return value as Record<string, unknown>;
}
/** Aggregate a reviewed local export. Absent metrics remain null. */
export function summarizeReport(report: unknown) {
  const root = object(report);
  if (root.format !== "bowl-diagnostics" || root.version !== 1)
    throw new TypeError("Unsupported Bowl diagnostic format");
  const sections = object(root.sections);
  function field(group: string, key: string, limit?: number): number | null {
    if (!Object.hasOwn(sections, group)) return null;
    const section = object(sections[group]);
    if (!Object.hasOwn(section, key)) return null;
    const value = section[key];
    if (limit !== undefined) {
      if (!Array.isArray(value) || value.length > limit)
        throw new TypeError("Invalid series");
      return value.length;
    }
    if (typeof value !== "number" || !Number.isSafeInteger(value) || value < 0)
      throw new TypeError("Invalid count");
    return value;
  }
  return {
    requests: field("network", "requests"),
    failures: field("network", "failures"),
    transferredBytes: field("network", "transferredBytes"),
    samples: field("performance", "samples", 60),
    events: field("timeline", "events", 200),
    scanned: field("accessibility", "scanned"),
  };
}
