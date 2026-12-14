from google import genai
from google.genai import types
from Users.video_processing import get_video_frames
import json

MODEL_NAME = "gemini-3.5-flash-lite"



def get_gemini_client():
    client = genai.Client()
    return client

def analyze_workout_frames(workout_video,selected_frames = None):
    client = get_gemini_client()
    frames = (
            selected_frames 
            if selected_frames is not None 
            else get_video_frames(workout_video)
    )
   
    contents = [
    """
        
    Examine these workout images in chronological order.

    Identify the most likely exercise and explain it in
    simple, beginner-friendly English.

    Follow these guidelines:

    1. Exercise Name:
       Give the most appropriate and recognisable exercise name.

    2. Visible Movement:
       Briefly describe what the person is doing.

    3. Instructions:
       Explain how to perform the exercise step by step.
       Divide the explanation into:
       - Starting position
       - Movement
       - Returning to starting position

       Use short, clear sentences.
       Write as if explaining the exercise to someone
       who has never performed it before.

    4. Equipment:
       Identify the equipment visible in the images.
       If none is visible, write Using Body Weight.
       
    4a.Weight Progression Advice:
        - For weighted exercises, tell users to start with an
            empty bar or very light weight.
        - Advise them to learn the movement and maintain
            proper form before increasing the weight.
        - Encourage them to increase weight gradually.
        - For bodyweight exercises, advise users to start
            with an easier version if needed.
        - Do not recommend specific weights.

    5. Category:
       Choose the most appropriate category:
       Strength, Cardio, Yoga, Mobility or Recovery.

    6. Difficulty:
       Suggest Beginner, Intermediate or Advanced.
       Base this only on the visible movement and complexity.
       If uncertain, state that it needs human review.

    Writing guidelines:
    - Use simple everyday English.
    - Avoid complicated fitness terminology.
    - Explain technical terms if they are necessary.
    - Avoid unnecessarily long explanations.
    - Do not repeat the same instruction.
    - Do not invent movements that are not visible.
    - Do not invent sets, repetitions or rest periods.
    - Do not provide medical diagnoses.
    - If the images do not provide enough evidence,
      clearly state that human review is needed.

    Return the result as valid JSON as exactly like this:
    
    {
        "exercise_name": "",
        "visible_movement": "",
        "instructions": {
        "starting_position": "",
        "movement": "",
        "returning_to_starting_position": ""
    },
        "equipment": "",
        "weight_progression_advice": "",
        "category": "",
        "difficulty": ""
        
    }
        

    """
       ]
    
    for frame_path in frames:
        
        with open(frame_path,"rb") as frame:
            image_data = frame.read()
            
        contents.append(
            types.Part.from_bytes(
                data = image_data,
                mime_type = "image/jpeg"
            )
        )
    response = client.models.generate_content(
        model = MODEL_NAME,
        contents = contents,
        config= types.GenerateContentConfig(
            response_mime_type = 'application/json'
        )
    )
    
    return json.loads(response.text)

def analyze_and_save_workout(workout_video):
    result = analyze_workout_frames(workout_video)
    
    workout_video.ai_analysis = result
    workout_video.analysis_status = "Completed"
    
    workout_video.save(
        update_fields = ['ai_analysis','analysis_status']
    )
    
    return result 