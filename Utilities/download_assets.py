import os
import requests
import zipfile
import io
import shutil

# Configuration
ASSETS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Assets'))
FONTS_DIR = os.path.join(ASSETS_DIR, 'fonts')
MUSIC_DIR = os.path.join(ASSETS_DIR, 'music')
BROLL_DIR = os.path.join(ASSETS_DIR, 'broll_library')
TRANSITIONS_DIR = os.path.join(ASSETS_DIR, 'transitions')

# Direct File URLs (More reliable than scraping download pages)
FONTS = {
    "Roboto-Regular.ttf": "https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Regular.ttf",
    "Roboto-Bold.ttf": "https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Bold.ttf",
    "Montserrat-Regular.ttf": "https://github.com/JulietaUla/Montserrat/raw/master/fonts/ttf/Montserrat-Regular.ttf",
    "Montserrat-Bold.ttf": "https://github.com/JulietaUla/Montserrat/raw/master/fonts/ttf/Montserrat-Bold.ttf"
}

MUSIC = {
    "Test_Song_1.mp3": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
    "Test_Song_2.mp3": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3"
}

BROLL = {
    "BigBuckBunny.mp4": "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
    "Sintel.mp4": "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/Sintel.mp4",
    "TearsOfSteel.mp4": "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/TearsOfSteel.mp4"
}

# Metal Shader for Transitions
CROSS_DISSOLVE_METAL = """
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
"""

WIPE_METAL = """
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
"""

ZOOM_METAL = """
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
"""

SHADERS = {
    "cross_dissolve.metal": CROSS_DISSOLVE_METAL,
    "wipe.metal": WIPE_METAL,
    "zoom.metal": ZOOM_METAL
}

def download_file(url, desc):
    print(f"Downloading {desc}...")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, stream=True)
        response.raise_for_status()
        return response.content
    except Exception as e:
        print(f"Failed to download {desc}: {e}")
        return None

def setup_directories():
    for d in [FONTS_DIR, MUSIC_DIR, TRANSITIONS_DIR, BROLL_DIR]:
        if not os.path.exists(d):
            os.makedirs(d)
            print(f"Created directory: {d}")

def process_fonts():
    for filename, url in FONTS.items():
        if os.path.exists(os.path.join(FONTS_DIR, filename)):
             print(f"Skipping existing font: {filename}")
             continue
        content = download_file(url, f"Font: {filename}")
        if content:
            target_path = os.path.join(FONTS_DIR, filename)
            with open(target_path, 'wb') as f:
                f.write(content)
            print(f"Installed {filename}")

def process_music():
    for filename, url in MUSIC.items():
        if os.path.exists(os.path.join(MUSIC_DIR, filename)):
             print(f"Skipping existing music: {filename}")
             continue
        content = download_file(url, f"Music: {filename}")
        if content:
            target_path = os.path.join(MUSIC_DIR, filename)
            with open(target_path, 'wb') as f:
                f.write(content)
            print(f"Saved {filename}")

def process_broll():
    for filename, url in BROLL.items():
        if os.path.exists(os.path.join(BROLL_DIR, filename)):
             print(f"Skipping existing broll: {filename}")
             continue
        content = download_file(url, f"B-Roll: {filename}")
        if content:
            target_path = os.path.join(BROLL_DIR, filename)
            with open(target_path, 'wb') as f:
                f.write(content)
            print(f"Saved {filename}")

def process_transitions():
    for filename, content in SHADERS.items():
        shader_path = os.path.join(TRANSITIONS_DIR, filename)
        with open(shader_path, 'w') as f:
            f.write(content)
        print(f"Created transition shader: {filename}")

def main():
    print("--- Starting Asset Download ---")
    setup_directories()
    process_fonts()
    process_music()
    process_broll()
    process_transitions()
    print("--- Asset Download Complete ---")

if __name__ == "__main__":
    main()
