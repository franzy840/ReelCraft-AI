import AVFoundation
import CoreMedia
import os

def test_video_load(file_path):
    print(f"Testing file: {file_path}")
    if not os.path.exists(file_path):
        print("File does not exist!")
        return

    url = AVFoundation.NSURL.fileURLWithPath_(file_path)
    asset = AVFoundation.AVURLAsset.assetWithURL_(url)
    
    if not asset:
        print("Failed to create AVAsset")
        return

    duration = asset.duration()
    seconds = CoreMedia.CMTimeGetSeconds(duration)
    print(f"Duration: {seconds} seconds")
    
    # Check tracks
    tracks = asset.tracksWithMediaType_(AVFoundation.AVMediaTypeVideo)
    print(f"Video Tracks: {len(tracks)}")
    if tracks:
        print(f"Track 1: {tracks[0]}")

if __name__ == "__main__":
    test_file = "/Users/francisrajan/Browser-use/ReelCraft_AI/Assets/broll_library/BigBuckBunny.mp4"
    test_video_load(test_file)
