"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { replayPolicy, parseDay } = require("../../docs/calc.js");
const vectors = require("../fixtures/policy-vectors.json");
for (const item of vectors.cases) {
  test("SYNTHETIC policy " + JSON.stringify(item), () => {
    const value = replayPolicy(item);
    assert.deepEqual(value.free, item.free);
    assert.deepEqual(value.charges, item.charges);
  });
}
for (const value of ["2026-02-29", "0000-01-01", "2026-13-01", "2026-1-01", "x"]) {
  test("Reject invalid date " + value, () => assert.throws(() => parseDay(value)));
}
for (const changes of [{end:"2026-10-01"},{freeDays:-1},{freeDays:1.5},{offset:2},{basis:"working"},{end:"2040-01-01"}]) {
  test("Reject invalid policy " + JSON.stringify(changes), () => {
    assert.throws(() => replayPolicy({...vectors.cases[0], ...changes}));
  });
}
