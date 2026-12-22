// SPDX-License-Identifier: GPL-2.0-or-later
// For the final pass's motion rules, per render pixel: the nearest and the farthest depth in the 3x3 pixels around it, its own (as 1024 * near / distance, 0 = infinitely far; the factor keeps far depths exact enough in half floats) and which of the nine is the nearest. The nearest one is
// negative on an outline: it is over 10 % nearer than the farthest one and moves differently (over half an output pixel). Kept for one frame, so that the final pass can tell what the history shows at a place.
Texture2D<float2> tMV : register(t1); Texture2D<float> tDepth : register(t2); RWTexture2D<float4> uD : register(u10); SamplerState smp : register(s0);
cbuffer CB : register(b1) { float4 c0, c1, c2, c3; uint4 c4; float4 c5; float4 c6, c7, c8; };      // c4 = out w, out h, reset, render w; c5.x = asuint(render h); c2.xy = motion scale; c8.x = inverted depth
[numthreads(8, 8, 1)] void main(uint3 id : SV_DispatchThreadID) {      // one thread per 2x2 pixels
  int2 R = int2(c4.w, asint(c5.x)), o = int2(id.xy) * 2; if (any(o >= R)) return; float2 E; tDepth.GetDimensions(E.x, E.y);
  float4x4 v; [unroll] for (int k = 0; k < 4; k++) { int2 q = int2(k & 1, k >> 1) * 2; float4 d = tDepth.GatherRed(smp, float2(o + q) / E); d = d * (c8.x == 0.0 ? -1024.0 : 1024.0) + (c8.x == 0.0 ? 1024.0 : 0.0); v[q.y][q.x] = d.w; v[q.y][q.x + 1] = d.z; v[q.y + 1][q.x] = d.x; v[q.y + 1][q.x + 1] = d.y; }      // the 4x4 pixels from o - 1 on
  [branch] if (any(o + 2 >= R)) {      // past the render size the texture holds anything: repeat the last pixel
    int2 z = R - o; [unroll] for (int y = 0; y < 4; y++) { if (z.x < 2) v[y][2] = v[y][1]; if (z.x < 3) v[y][3] = v[y][2]; } if (z.y < 2) v[2] = v[1]; if (z.y < 3) v[3] = v[2]; }
  float4 n0, n1, f0, f1; [unroll] for (int r = 0; r < 4; r++) { n0[r] = max(max(v[r].x, v[r].y), v[r].z); n1[r] = max(max(v[r].y, v[r].z), v[r].w); f0[r] = min(min(v[r].x, v[r].y), v[r].z); f1[r] = min(min(v[r].y, v[r].z), v[r].w); }
  [unroll] for (int t = 0; t < 4; t++) { int2 c = int2(t & 1, t >> 1); float4 a = c.x ? n1 : n0, b = c.x ? f1 : f0; float n = max(max(a[c.y], a[c.y + 1]), a[c.y + 2]), f = min(min(b[c.y], b[c.y + 1]), b[c.y + 2]), at = 4.0;
    [branch] if (n > f * 1.1) { int2 pn = 0, pf = 0; [unroll] for (int e = 8; e >= 0; e--) { int2 s = int2(e % 3, e / 3); float w = v[c.y + s.y][c.x + s.x]; if (w == n) { pn = s; at = e; } if (w == f) pf = s; }
      float2 mn = tMV.Load(int3(clamp(o + c + pn - 1, 0, R - 1), 0)) * c2.xy, mf = tMV.Load(int3(clamp(o + c + pf - 1, 0, R - 1), 0)) * c2.xy;
      if (any(abs((mn - mf) * float2(c4.xy)) > 0.5)) { if (all(abs(mn) * 60.0 < 1.0)) n = -n; else f = 2048.0; } }      // a fast turn (over 1/60 of the picture per frame): the eye can't follow it and edges would get rough. 2048 is nearer than anything, so the next frame trusts no history there
    uD[o + c] = float4(n, f, v[c.y + 1][c.x + 1], at); }
}
