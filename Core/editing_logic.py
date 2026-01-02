import random
from Core.video_processor import VideoProcessor

class EditingLogic:
    def __init__(self):
        self.processor = VideoProcessor()

    def generate_reel_plan(self, video_paths, target_duration=15, style="fast_cut"):
        """
        Analyzes input videos and generates a list of cuts (Edit Decision List).
        
        Args:
            video_paths (list): List of input video file paths.
            target_duration (float): Target length of the final reel in seconds.
            style (str): Editing style ("fast_cut", "cinematic", "linear").
            
        Returns:
            list: A list of dicts [{'source': path, 'start': float, 'duration': float}]
        """
        clips = []
        if not video_paths:
            return clips

        # 1. Get durations of all videos
        video_durations = {}
        valid_videos = []
        for path in video_paths:
            duration = self.processor.load_video(path)
            if duration > 0:
                video_durations[path] = duration
                valid_videos.append(path)

        if not valid_videos:
            return clips

        # 2. Determine cut logic based on style
        if style == "fast_cut":
            # Fast cuts: 1.5 to 3.0 seconds each
            min_cut = 1.5
            max_cut = 3.0
        else:
            # Cinematic: 3.0 to 5.0 seconds
            min_cut = 3.0
            max_cut = 5.0

        current_duration = 0
        
        # 3. Generate cuts until we hit target duration
        while current_duration < target_duration:
            # Pick a random video
            source = random.choice(valid_videos)
            total_len = video_durations[source]
            
            # Pick a random length
            cut_len = random.uniform(min_cut, max_cut)
            
            # Adjust if we are exceeding target
            if current_duration + cut_len > target_duration:
                cut_len = target_duration - current_duration
            
            # Pick a random start time (ensure it fits)
            if total_len <= cut_len:
                start_time = 0
                cut_len = total_len # Take whole video if short
            else:
                start_time = random.uniform(0, total_len - cut_len)
            
            clips.append({
                'source': source,
                'start': start_time,
                'duration': cut_len
            })
            
            current_duration += cut_len
            
        return clips
