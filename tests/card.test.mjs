import assert from "node:assert/strict";
import { test } from "node:test";

import { axis, fill, hours, knob, language, lasts, order, short, vent } from "../custom_components/bbq_pilot/frontend/bbq-pilot-card.js";

test("the advice names the vent to move", () => {
  const t = { open: "both", openOne: ["bottom, a touch", "bottom", "top, a touch", "top"], hold: "fine" };
  assert.equal(order(t, "open", [0.125, 0.25], [0.15625, 0.25]), "bottom, a touch");
  assert.equal(order(t, "open", [0.125, 0.25], [0.5, 0.25]), "bottom");
  assert.equal(order(t, "open", [1, 0.125], [1, 0.1875]), "top, a touch");
  assert.equal(order(t, "open", [0.125, 0.25], [0.5, 1]), "both");
  assert.equal(order(t, "hold", [0.125, 0.25], [0.125, 0.25]), "fine");
});

test("names of the probes lose the words they share", () => {
  assert.deepEqual(short(["IHT-2PB 1259 Temperature Probe 1", "IHT-2PB 1259 Temperature Probe 2", "iBBQ 94EC Temperature Probe 1"]), ["IHT-2PB 1259 · 1", "IHT-2PB 1259 · 2", "iBBQ 94EC · 1"]);
  assert.deepEqual(short(["Probe 1", "Probe 2"]), ["Probe 1", "Probe 2"]);
  assert.deepEqual(short(["Grill probe"]), ["Grill probe"]);
  assert.deepEqual(short(["Left probe", "Left probe"]), ["Left probe", "Left probe"]);
});

test("durations", () => {
  assert.equal(lasts(95 * 60), "1 h 35");
  assert.equal(lasts(7200), "2 h");
  assert.equal(lasts(-5), "0 min");
});

test("axis holds all the values with round steps", () => {
  for (const values of [[84, 118, 102], [3, 95], [110, 110], [-8, 20], [180, 246]]) {
    const { from, to, steps } = axis(values);
    assert.ok(from <= Math.min(...values) && to >= Math.max(...values));
    assert.ok(steps.length >= 2 && steps.length <= 6, `${values}: ${steps}`);
    assert.equal(steps.at(-1), to);
  }
});

test("hours are round and not too many", () => {
  const from = Date.UTC(2026, 11, 27, 8, 7) / 1000;
  for (const long of [900, 3600, 6 * 3600, 20 * 3600]) {
    const marks = hours(from, from + long);
    assert.ok(marks.length <= 6, `${long}: ${marks.length}`);
    for (const time of marks) assert.equal(new Date(time * 1000).getMinutes() % 15, 0);
  }
});

test("vents show the advised position only when it changes", () => {
  assert.ok(!vent(0.5, 0.5).includes("wanted"));
  assert.ok(vent(0.5, 0.25).includes("wanted"));
  assert.ok(vent(0.5, 0).includes("wanted"));
  assert.ok(!vent(0).includes("air"));
});

test("knobs show how far they are turned, and where to put them", () => {
  assert.ok(!knob(0.5, 0.5).includes("goal"));
  assert.ok(knob(0.5, 0).includes("goal"));
  assert.ok(!knob(0).includes("turned"));
  assert.ok(!knob(1).includes("NaN"));
});

test("texts", () => {
  assert.equal(language({ locale: { language: "it-IT" } }), "it");
  assert.equal(language({ language: "de" }), "en");
  assert.equal(fill("{a} – {b}", { a: 1, b: 2 }), "1 – 2");
});
