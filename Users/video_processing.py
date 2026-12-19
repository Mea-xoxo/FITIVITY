import os 
import subprocess

def extract_video_frames(workout_video):
    video_path = workout_video.video_file.path
    
    start_time = workout_video.start_time
    end_time = workout_video.end_time
    
    if end_time is None or end_time <= start_time:
        raise ValueError("Please enter a valid start and end time!")
    
    duration = end_time - start_time
    
    output_folder = os.path.join(
        'extracted_frames',
        str(workout_video.id)
    )
    
    os.makedirs(output_folder,exist_ok = True)
    
    #Remove previously extracted frames
    for filename in os.listdir(output_folder):
        if filename.lower().endswith('jpg'):
            os.remove(os.path.join(output_folder,filename))
    
    output_pattern = os.path.join(
        output_folder,
        'frame_%03d.png'
        
    )
    
    command = [
        r'C:\Users\Mea-B\Downloads\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe',
        '-i',video_path,
        '-vf','fps= 0.5',
        '-y',
        '-ss',str(start_time),
        '-t',str(duration),
        output_pattern,
        
    ]
    
    subprocess.run(
        command,
        check = True,
        capture_output= True,
        text = True
    )
    
    return output_folder

def get_video_frames(workout_video):
    output_folder = os.path.join(
        'extracted_frames',
        str(workout_video.id)
    )
    
    frames = []
    
    for filename in sorted(os.listdir(output_folder)):
        if filename.lower().endswith(('.jpg', '.png')):
            frame_path = os.path.join(
                output_folder,
                filename
            )
            
            frames.append(frame_path)
            
    return frames