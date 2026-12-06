/* Civil-date policy replay. SYNTHETIC inputs in the page. No network requests. */
"use strict";
const horizon = 3660;
function parseDay(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) throw new Error("Use YYYY-MM-DD dates.");
  const year = Number(value.slice(0, 4));
  if (year < 1) throw new Error("The year must be between 0001 and 9999.");
  const parsed = new Date(value + "T00:00:00Z");
  if (!Number.isFinite(parsed.getTime()) || parsed.toISOString().slice(0, 10) !== value)
    throw new Error("Enter a real civil date.");
  return Math.round(parsed.getTime() / 86400000);
}
function formatDay(day) {
  const result = new Date(day * 86400000).toISOString().slice(0, 10);
  if (!/^\d{4}-/.test(result)) throw new Error("Date range exceeds year 9999.");
  return result;
}
function replayPolicy(input) {
  const start = parseDay(input.start), end = parseDay(input.end);
  if (!Number.isInteger(input.freeDays) || input.freeDays < 0 || input.freeDays > horizon)
    throw new Error("Free days must be an integer from 0 to 3660.");
  if (![0, 1].includes(input.offset) || typeof input.includeEnd !== "boolean")
    throw new Error("Choose explicit opening and closing day settings.");
  if (!["calendar", "business"].includes(input.basis)) throw new Error("Choose a day basis.");
  if (end < start || end - start > horizon) throw new Error("Check event order and the 3660-day limit.");
  const closed = new Set((input.closed || []).map(parseDay));
  const first = start + input.offset;
  formatDay(first);
  const maxDay = parseDay("9999-12-31");
  const last = end - (input.includeEnd ? 0 : 1);
  const free = [], charges = [];
  for (let day = first; day <= Math.min(first + horizon, maxDay); day++) {
    if (day > last && free.length === input.freeDays) break;
    const weekday = new Date(day * 86400000).getUTCDay();
    if (closed.has(day) || (input.basis === "business" && (weekday === 0 || weekday === 6))) continue;
    if (free.length < input.freeDays) free.push(formatDay(day));
    else charges.push(formatDay(day));
  }
  if (free.length !== input.freeDays) throw new Error("Allowance cannot be reached within the model horizon.");
  return { free, charges, countingStart: formatDay(first) };
}
if (typeof module !== "undefined") module.exports = { replayPolicy, parseDay };
if (typeof document !== "undefined") {
  const form = document.querySelector("form");
  form.addEventListener("submit", event => {
    event.preventDefault();
    const values = new FormData(form);
    const output = document.getElementById("result");
    try {
      const input = {
        start: values.get("start"), end: values.get("end"),
        freeDays: Number(values.get("free")), basis: values.get("basis"),
        offset: Number(values.get("offset")), includeEnd: values.get("includeEnd") === "yes",
        closed: String(values.get("closed")).split(/[\s,]+/).filter(Boolean)
      };
      const result = replayPolicy(input);
      document.getElementById("free-count").textContent = result.free.length;
      document.getElementById("charge-count").textContent = result.charges.length;
      output.textContent = "SYNTHETIC policy illustration. Opening event " + input.start +
        ", closing event " + input.end + ". Counting begins " + result.countingStart +
        ". Day basis: " + (input.basis === "business" ? "Monday–Friday" : "calendar days") +
        ". Closing day: " + (input.includeEnd ? "included when eligible" : "excluded") +
        ". Free dates " + (result.free.join(", ") || "none") +
        ". Modeled charge dates " + (result.charges.join(", ") || "none") +
        ". No input rows are used or excluded by this form.";
    } catch (error) {
      document.getElementById("free-count").textContent = "—";
      document.getElementById("charge-count").textContent = "—";
      output.textContent = error.message;
    }
  });
  form.requestSubmit();
}
