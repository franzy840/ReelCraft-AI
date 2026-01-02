
#include <metal_stdlib>
using namespace metal;

kernel void zoom(texture2d<float, access::read> inTexture1 [[texture(0)]],
                 texture2d<float, access::read> inTexture2 [[texture(1)]],
                 texture2d<float, access::write> outTexture [[texture(2)]],
                 constant float &progress [[buffer(0)]],
                 uint2 gid [[thread_position_in_grid]]) {
    // Simple zoom blend (pseudo-code logic)
    float4 color1 = inTexture1.read(gid);
    float4 color2 = inTexture2.read(gid);
    
    // In a real implementation, we would sample neighbors to create a blur
    // For now, we just mix them with a slight intensity curve
    float intensity = 1.0 - abs(progress - 0.5) * 2.0;
    float4 outColor = mix(color1, color2, progress);
    
    outTexture.write(outColor + float4(intensity * 0.2), gid);
}
