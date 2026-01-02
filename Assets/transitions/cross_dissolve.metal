
#include <metal_stdlib>
using namespace metal;

kernel void cross_dissolve(texture2d<float, access::read> inTexture1 [[texture(0)]],
                           texture2d<float, access::read> inTexture2 [[texture(1)]],
                           texture2d<float, access::write> outTexture [[texture(2)]],
                           constant float &progress [[buffer(0)]],
                           uint2 gid [[thread_position_in_grid]]) {
    float4 color1 = inTexture1.read(gid);
    float4 color2 = inTexture2.read(gid);
    float4 outColor = mix(color1, color2, progress);
    outTexture.write(outColor, gid);
}
