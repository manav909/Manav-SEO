// US state map for the report: state paths, borders and centroids (Albers USA, 975 x 610). Run from the work folder's node_modules.
import fs from 'fs';
import { geoAlbersUsa, geoPath } from 'd3-geo';
import { feature, mesh } from 'topojson-client';
const us = JSON.parse(fs.readFileSync('node_modules/us-atlas/states-10m.json'));
const path = geoPath(geoAlbersUsa().scale(1300).translate([487.5, 305]));
const st = feature(us, us.objects.states).features;
const out = { states: st.map(f => ({ id: f.id, d: path(f) })), borders: path(mesh(us, us.objects.states, (a, b) => a !== b)), centroid: {} };
for (const f of st) { const c = path.centroid(f); if (c && !isNaN(c[0])) out.centroid[f.id] = c.map(v => Math.round(v * 10) / 10); }
fs.writeFileSync(process.argv[2] || 'map.json', JSON.stringify(out));
console.log('map', out.states.length);
