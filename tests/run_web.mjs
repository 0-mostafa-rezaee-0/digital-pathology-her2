// Runs the browser code on one image from stdin and prints the result. Used by the parity test.
import { readFileSync } from "node:fs";
import { readCells, scoreCells } from "../web/her2.mjs";

const { w, h, factor, thresholds, rgba } = JSON.parse(readFileSync(0, "utf8"));
const cells = readCells(new Uint8Array(Buffer.from(rgba, "base64")), w, h, factor);
const { each, ...score } = scoreCells(cells.map((c) => c.sectors), thresholds);
console.log(JSON.stringify({ cells, score }));
