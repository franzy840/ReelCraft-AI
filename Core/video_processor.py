import AVFoundation
import CoreMedia
import Quartz
from PyQt6.QtCore import QObject, pyqtSignal, QEventLoop
import os

class VideoProcessor(QObject):
    """
    Handles video processing using AVFoundation.
    """
    processing_progress = pyqtSignal(float)
    processing_finished = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.asset = None
        self.player_item = None
        
    def load_video(self, file_path):
        """
        Loads a video file into an AVAsset.
        """
        if not os.path.exists(file_path):
            print(f"Error: File not found: {file_path}")
            return 0.0

        url = AVFoundation.NSURL.fileURLWithPath_(file_path)
        self.asset = AVFoundation.AVURLAsset.assetWithURL_(url)
        
        # Get duration
        duration = self.asset.duration()
        seconds = CoreMedia.CMTimeGetSeconds(duration)
        
        # Validation
        if seconds == 0:
            print(f"Warning: Loaded video has 0 duration: {file_path}")
            # Check tracks
            tracks = self.asset.tracksWithMediaType_(AVFoundation.AVMediaTypeVideo)
            if not tracks:
                 print("Error: No video tracks found!")
            else:
                 print(f"Found {len(tracks)} video tracks.")
        else:
            print(f"Video loaded: {file_path}, Duration: {seconds}s")
            
        return seconds

    def extract_segment(self, start_time, end_time, output_path):
        """
        Extracts a segment from the video (Stub).
        """
        # Implementation would involve AVAssetExportSession
        pass
    
    def get_thumbnail(self, time_seconds):
        """
        Generates a thumbnail at a specific time.
        """
        if not self.asset:
            return None
            
        generator = AVFoundation.AVAssetImageGenerator.assetImageGeneratorWithAsset_(self.asset)
        generator.setAppliesPreferredTrackTransform_(True)
        
        time = CoreMedia.CMTimeMakeWithSeconds(time_seconds, 600)
        # actual_time = CoreMedia.CMTime() # output param
        
        try:
            image_ref, actual_time, error = generator.copyCGImageAtTime_actualTime_error_(time, None, None)
            if error:
                print(f"Error generating thumbnail: {error}")
                return None
            return image_ref
        except Exception as e:
            print(f"Exception generating thumbnail: {e}")
            return None

    def stitch_clips(self, clips, output_path):
        """
        Stitches multiple clips into a single video file.
        clips: List of dicts {'source': path, 'start': float, 'duration': float}
        """
        if not clips:
            return False

        # Ensure output directory exists
        output_dir = os.path.dirname(output_path)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # Clean up existing file
        if os.path.exists(output_path):
            try:
                os.remove(output_path)
            except OSError as e:
                print(f"Error removing existing file: {e}")
                return False

        composition = AVFoundation.AVMutableComposition.composition()
        video_track = composition.addMutableTrackWithMediaType_preferredTrackID_(
            AVFoundation.AVMediaTypeVideo, 
            AVFoundation.kCMPersistentTrackID_Invalid
        )
        audio_track = composition.addMutableTrackWithMediaType_preferredTrackID_(
            AVFoundation.AVMediaTypeAudio, 
            AVFoundation.kCMPersistentTrackID_Invalid
        )

        insert_time = CoreMedia.kCMTimeZero
        
        for clip in clips:
            source_path = clip['source']
            start_sec = clip['start']
            dur_sec = clip['duration']
            
            url = AVFoundation.NSURL.fileURLWithPath_(source_path)
            asset = AVFoundation.AVURLAsset.assetWithURL_(url)
            
            # Get tracks from source
            asset_video_tracks = asset.tracksWithMediaType_(AVFoundation.AVMediaTypeVideo)
            asset_audio_tracks = asset.tracksWithMediaType_(AVFoundation.AVMediaTypeAudio)
            
            if not asset_video_tracks:
                print(f"No video track in {source_path}")
                continue
                
            source_video_track = asset_video_tracks[0]
            
            # Time range to insert
            start_cm = CoreMedia.CMTimeMakeWithSeconds(start_sec, 600)
            duration_cm = CoreMedia.CMTimeMakeWithSeconds(dur_sec, 600)
            time_range = CoreMedia.CMTimeRangeMake(start_cm, duration_cm)
            
            try:
                # Insert video
                video_track.insertTimeRange_ofTrack_atTime_error_(
                    time_range, source_video_track, insert_time, None
                )
                
                # Insert audio if available
                if asset_audio_tracks:
                    source_audio_track = asset_audio_tracks[0]
                    audio_track.insertTimeRange_ofTrack_atTime_error_(
                        time_range, source_audio_track, insert_time, None
                    )
                
                # Advance insert cursor
                insert_time = CoreMedia.CMTimeAdd(insert_time, duration_cm)
                
            except Exception as e:
                print(f"Error inserting clip {source_path}: {e}")

        # Export
        if os.path.exists(output_path):
            os.remove(output_path)
            
        exporter = AVFoundation.AVAssetExportSession.exportSessionWithAsset_presetName_(
            composition, AVFoundation.AVAssetExportPresetHighestQuality
        )
        
        output_url = AVFoundation.NSURL.fileURLWithPath_(output_path)
        exporter.setOutputURL_(output_url)
        exporter.setOutputFileType_(AVFoundation.AVFileTypeMPEG4)
        
        print("Starting async export...")
        # Use simple busy-wait to avoid QEventLoop crash risks with PyObjC
        semaphore = {'done': False}
        def handler():
            semaphore['done'] = True
            
        exporter.exportAsynchronouslyWithCompletionHandler_(handler)
        
        # Wait loop (max 30 seconds)
        import time
        start_wait = time.time()
        while not semaphore['done']:
            if time.time() - start_wait > 30:
                print("Export timed out!")
                return False
            time.sleep(0.1)
            
        status = exporter.status()
        print(f"Export finished with status: {status}")
            
        if status == AVFoundation.AVAssetExportSessionStatusCompleted:
            print("Export success!")
            return True
        else:
            print(f"Export failed: {exporter.error()}")
            return False
