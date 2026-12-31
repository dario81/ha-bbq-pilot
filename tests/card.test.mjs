import assert from "node:assert/strict";
import { test } from "node:test";

import { apart, axis, discVent, fill, hours, knob, language, lasts, leverAt, leverVent, order, settled, short, sliver, vent } from "../custom_components/bbq_pilot/frontend/bbq-pilot-card.js";

test("the advice names the vent to move", () => {
  const t = { open: "both", openOne: ["bottom, a touch", "bottom", "top, a touch", "top"], hold: "fine" };
  assert.equal(order(t, "open", [0.125, 0.25], [0.15625, 0.25]), "bottom, a touch");
  assert.equal(order(t, "open", [0.125, 0.25], [0.5, 0.25]), "bottom");
  assert.equal(order(t, "open", [1, 0.125], [1, 0.1875]), "top, a touch");
  assert.equal(order(t, "open", [0.125, 0.25], [0.5, 1]), "both");
  assert.equal(order(t, "hold", [0.125, 0.25], [0.125, 0.25]), "fine");
});

test("names of the probes lose the words they share", () => {
  assert.deepEqual(short(["Alpha 12 Temperature Probe 1", "Alpha 12 Temperature Probe 2", "Beta 34 Temperature Probe 1"]), ["Alpha 12 · 1", "Alpha 12 · 2", "Beta 34 · 1"]);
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

test("the vents of the Master-Touch follow the ones measured on a real grill", () => {
  const t = { leverAt: ["{n}", "{n}-{m}", "half {n}-{m}", "before {m}", "just before {m}", "just after {n}", "after {n}"], sliver: "{n}%", allFree: "free", allShut: "shut" };
  assert.deepEqual([0, 0.0625, 0.125, 0.25, 0.5, 0.75, 1].map((v) => leverAt(t, v)), ["1", "half 1-2", "before 2", "2", "2-3", "3", "4"]);
  assert.deepEqual([0, 0.125, 0.25, 0.5, 0.75, 1].map((v) => sliver(t, v)), ["shut", "25%", "35%", "60%", "80%", "free"]);
  assert.ok(Math.abs(apart(0.5) - 0.808) < 0.001);
  for (const draw of [leverVent, discVent]) {
    for (const v of [0, 0.0625, 0.25, 1]) assert.ok(!draw(v, 0.5).includes("NaN"));
    assert.ok(draw(0.25, 0.125).includes("goal"));
    assert.ok(!draw(0.25, 0.25).includes("goal"));
  }
});

test("only the last of some quick changes counts", () => {
  assert.deepEqual(settled([[0, "a"], [100, "b"], [105, "c"], [130, "d"], [400, "e"]]), [[0, "a"], [130, "d"], [400, "e"]]);
  assert.deepEqual(settled([[0, "a"], [20, "b"]]), [[0, "a"], [20, "b"]]);
});
