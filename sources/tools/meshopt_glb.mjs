/* Compresse un glTF binaire avec meshoptimizer (extension standard EXT_meshopt_compression), sans quantification :
   mêmes sommets, mêmes noms de nœuds, mêmes coordonnées ; seules les données binaires sont codées.
   Usage : node tools/meshopt_glb.mjs entree.glb sortie.glb
   Le jeu décode avec meshopt_decoder (src/essai/73b-meshopt.js) avant la lecture habituelle. */
import fs from 'fs';
import { MeshoptEncoder as E } from './vendor/meshopt_encoder.mjs';
const [, , src, dst] = process.argv;
const buf = fs.readFileSync(src);
if (buf.readUInt32LE(0) !== 0x46546C67) throw new Error('glb invalide');
const jl = buf.readUInt32LE(12), J = JSON.parse(buf.subarray(20, 20 + jl).toString('utf8'));
const bo = 20 + jl + 8, bin = buf.subarray(bo, bo + buf.readUInt32LE(20 + jl));
if ((J.extensionsUsed || []).includes('EXT_meshopt_compression')) { fs.copyFileSync(src, dst); process.exit(0); }
await E.ready;
const NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }, SZ = { 5126: 4, 5125: 4, 5123: 2, 5121: 1, 5122: 2, 5120: 1 };
const role = new Map();   // bufferView → {mode, stride, count}
const idx = new Set();
for (const m of J.meshes || []) for (const p of m.primitives) if (p.indices !== undefined) idx.add(p.indices);
J.accessors.forEach((a, i) => {
  if (a.bufferView === undefined || a.sparse) return;
  const bv = J.bufferViews[a.bufferView], es = NC[a.type] * SZ[a.componentType];
  let r;
  if (idx.has(i)) r = { mode: (a.count % 3 === 0 && es >= 2) ? 'TRIANGLES' : 'INDICES', stride: es, count: a.count };
  else r = { mode: 'ATTRIBUTES', stride: bv.byteStride || es, count: a.count };
  if (r.mode === 'ATTRIBUTES' && (r.stride % 4 || r.stride > 256)) r = null;
  if (r && r.mode !== 'ATTRIBUTES' && r.stride !== 2 && r.stride !== 4) r = null;
  const old = role.get(a.bufferView);
  if (old === undefined) role.set(a.bufferView, r && (a.byteOffset || 0) === 0 && r.count * r.stride === bv.byteLength ? r : null);
  else role.set(a.bufferView, null);   // vue partagée entre plusieurs accesseurs : laissée telle quelle
});
const parts = []; let off = 0;
const put = b => { const o = off; parts.push(Buffer.from(b)); off += b.length; const pad = (4 - off % 4) % 4; if (pad) { parts.push(Buffer.alloc(pad)); off += pad; } return o; };
const fbLen = [];
J.bufferViews.forEach((bv, i) => {
  const raw = bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength), r = role.get(i);
  if (!r) { bv.byteOffset = put(raw); bv.buffer = 0; return; }
  const src = new Uint8Array(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength));
  const enc = r.mode === 'ATTRIBUTES' ? E.encodeVertexBuffer(src, r.count, r.stride)
    : r.mode === 'TRIANGLES' ? E.encodeIndexBuffer(src, r.count, r.stride) : E.encodeIndexSequence(src, r.count, r.stride);
  const o = put(enc);
  bv.extensions = { EXT_meshopt_compression: { buffer: 0, byteOffset: o, byteLength: enc.length, byteStride: r.stride, count: r.count, mode: r.mode } };
  bv.buffer = 1; bv.byteOffset = fbLen.reduce((s, x) => s + x, 0); fbLen.push(Math.ceil(bv.byteLength / 4) * 4);
});
const body = Buffer.concat(parts);
J.buffers = [{ byteLength: body.length }, { byteLength: Math.max(4, fbLen.reduce((s, x) => s + x, 0)), extensions: { EXT_meshopt_compression: { fallback: true } } }];
for (const k of ['extensionsUsed', 'extensionsRequired']) J[k] = [...new Set([...(J[k] || []), 'EXT_meshopt_compression'])];
let js = Buffer.from(JSON.stringify(J)); const jp = (4 - js.length % 4) % 4; js = Buffer.concat([js, Buffer.alloc(jp, 0x20)]);
const out = Buffer.alloc(12 + 8 + js.length + 8 + body.length);
out.writeUInt32LE(0x46546C67, 0); out.writeUInt32LE(2, 4); out.writeUInt32LE(out.length, 8);
out.writeUInt32LE(js.length, 12); out.writeUInt32LE(0x4E4F534A, 16); js.copy(out, 20);
out.writeUInt32LE(body.length, 20 + js.length); out.writeUInt32LE(0x004E4942, 24 + js.length); body.copy(out, 28 + js.length);
fs.writeFileSync(dst, out);
