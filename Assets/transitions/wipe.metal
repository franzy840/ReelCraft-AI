
#include <metal_stdlib>
using namespace metal;

kernel void wipe(texture2d<float, access::read> inTexture1 [[texture(0)]],
                 texture2d<float, access::read> inTexture2 [[texture(1)]],
                 texture2d<float, access::write> outTexture [[texture(2)]],
                 constant float &progress [[buffer(0)]],
                 uint2 gid [[thread_position_in_grid]]) {
    float width = float(inTexture1.get_width());
    float uv_x = float(gid.x) / width;
    
    float4 color;
    if (uv_x < progress) {
        color = inTexture2.read(gid);
    } else {
        color = inTexture1.read(gid);
    }
    outTexture.write(color, gid);
}
