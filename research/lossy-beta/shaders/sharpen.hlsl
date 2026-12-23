// SPDX-License-Identifier: GPL-2.0-or-later
// AMD's sharpening (RCAS of FidelityFX Super Resolution 1, Copyright (c) Advanced Micro Devices, Inc., MIT license, see NOTICE.md) as the FSR 4 DLL runs it: on the tone-mapped picture, then the
// inverse tone mapping. Added: LoneDots. A pixel that stands out from all four neighbours is brought back to within a step of the nearest one (a smaller step takes distant detail away), before the sharpening would raise it further.
Texture2D<float4> tIn : register(t18); RWTexture2D<float4> uOut : register(u11);
#ifdef AE
Texture2D<float> tExp : register(t17);
#else
Texture2D<float> tExp : register(t6);
#endif
cbuffer CB : register(b0) { float4 c0, c1; };      // c0.x = strength, c0.y = LoneDots' step (tone-mapped); c1.x = pre exposure
float luma2(float3 c) { return (c.b + c.r) * 0.5 + c.g; }
[numthreads(8, 8, 1)] void main(uint3 id : SV_DispatchThreadID) {
  int2 P = int2(id.xy); float3 b = tIn.Load(int3(P, 0), int2(0, -1)).rgb, d = tIn.Load(int3(P, 0), int2(-1, 0)).rgb, e = tIn.Load(int3(P, 0)).rgb, f = tIn.Load(int3(P, 0), int2(1, 0)).rgb, h = tIn.Load(int3(P, 0), int2(0, 1)).rgb;
  float3 lo = min(min(b, d), min(f, h)), hi = max(max(b, d), max(f, h));
  e = max(clamp(e, lo - c0.y, hi + c0.y), 0.0);      // each channel by its own neighbours: a shift taken from one channel would make a coloured dot flash
  float bL = luma2(b), dL = luma2(d), eL = luma2(e), fL = luma2(f), hL = luma2(h), mn = min(min(bL, dL), min(fL, hL)), mx = max(max(bL, dL), max(fL, hL));
  float nz = 1.0 - 0.5 * saturate(abs(0.25 * (bL + dL + fL + hL) - eL) / max(max(mx, eL) - min(mn, eL), 1e-6));      // half as much on noise
  float3 l3 = max(-lo * saturate(eL / max(mn, 1e-6)) * 0.25 / max(hi, 1e-6), (1.0 - hi) / min(4.0 * lo - 4.0, -1e-6)); float w = max(-0.1875, min(max(l3.r, max(l3.g, l3.b)), 0.0)) * c0.x * nz;
  float3 v = ((b + d + f + h) * w + e) / (4.0 * w + 1.0); float ex = tExp.Load(int3(0, 0, 0)); if (ex == 0.0) ex = 1.0;
  uOut[P] = (max((exp2(v * 12.28870391845703125) - 1.0) * 0.006666666828095912933349609375, 0.0) * (c1.x / ex)).rgbr;
}
