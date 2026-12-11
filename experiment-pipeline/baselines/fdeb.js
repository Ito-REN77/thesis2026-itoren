/*
 FDEB（Holten & van Wijk, EuroVis 2009）のベースライン。

 実装: upphiminn/d3.ForceBundle の d3-ForceEdgeBundling.js（vendor/ に同梱。GPL-2.0）
       https://github.com/upphiminn/d3.ForceBundle  commit 467c068f237ca1436c0b4841d2b5d2a81c1c7f94
 パラメータ: ライブラリの既定値をそのまま使う（こちらでは調整しない）。
       K=0.1, S0=0.1, P0=1, P_rate=2, C=6, I0=90, I_rate=2/3, compatibility_threshold=0.6

   node baselines/fdeb.js --dataset eurosis.json --out out.json

 元: theme2026-itoren/bundling_comparison/run_fdeb.js（入出力だけパイプラインに合わせた）
*/
"use strict";

const fs = require("fs");
const path = require("path");

const WINDOW_SIZE = 10000; // evaluate.py と同じ座標系
const N_SAMPLES = 100;

global.d3 = {}; // ライブラリはグローバルの d3 に生える作り
require(path.join(__dirname, "vendor", "d3-ForceEdgeBundling.js"));

function arg(name) {
  const i = process.argv.indexOf(`--${name}`);
  if (i < 0 || i + 1 >= process.argv.length) throw new Error(`--${name} がありません`);
  return process.argv[i + 1];
}

function load(datasetPath) {
  const data = JSON.parse(fs.readFileSync(datasetPath, "utf8"));
  const xs = data.nodes.map((n) => n.x), ys = data.nodes.map((n) => n.y);
  const minX = Math.min(...xs), minY = Math.min(...ys);
  const scale = WINDOW_SIZE / Math.max(Math.max(...xs) - minX, Math.max(...ys) - minY);
  const nodes = {};
  for (const n of data.nodes) nodes[String(n.id)] = { x: (n.x - minX) * scale, y: (n.y - minY) * scale };
  const edges = (data.edges || data.links || []).map((e) => ({ source: String(e.source), target: String(e.target) }));
  return { nodes, edges };
}

function resample(points, n) {
  const arc = [0];
  for (let i = 1; i < points.length; i++) {
    arc.push(arc[i - 1] + Math.hypot(points[i].x - points[i - 1].x, points[i].y - points[i - 1].y));
  }
  const total = arc[arc.length - 1];
  if (total < 1e-9) return Array.from({ length: n }, () => [points[0].x, points[0].y]);
  const out = [];
  let j = 0;
  for (let i = 0; i < n; i++) {
    const t = (total * i) / (n - 1);
    while (j < arc.length - 2 && arc[j + 1] < t) j++;
    const f = arc[j + 1] > arc[j] ? (t - arc[j]) / (arc[j + 1] - arc[j]) : 0;
    out.push([points[j].x + f * (points[j + 1].x - points[j].x), points[j].y + f * (points[j + 1].y - points[j].y)]);
  }
  return out;
}

const { nodes, edges } = load(arg("dataset"));
console.log(`nodes=${Object.keys(nodes).length}, edges=${edges.length}, node ${process.version}`);
const t0 = Date.now();
const result = d3.ForceEdgeBundling().nodes(nodes).edges(edges)();
console.log(`FDEB done in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
fs.writeFileSync(arg("out"), JSON.stringify(result.map((p) => resample(p, N_SAMPLES))));
