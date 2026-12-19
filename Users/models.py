from django.db import models
from django.contrib.auth.models import User
from django.conf import settings

class UserProfile(models.Model):
    user = models.OneToOneField(User,on_delete = models.CASCADE)
    fitness_goal = models.CharField(max_length = 50)
    workout_location = models.CharField(max_length = 20)
    fitness_level = models.CharField(max_length = 30)
    
    #Other Basic Information
    age = models.PositiveIntegerField()
    sex = models.CharField(max_length = 20)
    weight = models.DecimalField(max_digits=5, decimal_places = 2)
    
    
    def __str__(self):
        return self.user.username
                                                                   
    
class Fitivity(models.Model):
    name = models.CharField(max_length = 100)
    description = models.TextField()
    category_choices = [
        ('Strength', 'Strength'),
        ('General Fitness', 'General Fitness'),
        ('Cardio', 'Cardio'),
        ('Yoga', 'Yoga'),
        ('Mobility', 'Mobility'),
        ('Recovery', 'Recovery'),
]

    category = models.CharField(
        max_length = 50,
        choices = category_choices
     )
    
    difficulty_choices = [
        ('Easy', 'Easy'),
        ('Intermediate', 'Intermediate'),
        ('Hard', 'Hard'),
          
    ]
    difficulty = models.CharField(
        max_length = 20,
        choices = difficulty_choices
        )
    
    location_choices = [
        ('Home','Home'),
        ('Gym','Gym'),
        ('Outdoors','Outdoors'),
    ]
    location = models.CharField(
        max_length = 20,
        choices = location_choices,
        )
    duration_minutes = models.PositiveIntegerField()
    video_url = models.URLField(blank = True)
    
    def __str__(self):
        return self.name
    

class WorkoutVideo(models.Model):
    title = models.CharField(max_length = 150)
    video_url =models.URLField(blank =True)
    video_file = models.FileField(
        upload_to = '',
        blank = True
    )
    start_time = models.FloatField(default = 0)
    end_time = models.FloatField(null = True, blank = True)
    
    ANALYSIS_STATUS_CHOICES=[
        ('Pending',"Pending"),
        ('Processing',"Processing"),
        ('Completed',"Completed"),
        ('Reviewed',"Reviewed"),
        ('Failed',"Failed"),
    ]
    
    analysis_status = models.CharField(
        max_length = 20,
        choices= ANALYSIS_STATUS_CHOICES,
        default = 'Pending'
    )
    
    
        
    ai_analysis = models.TextField(blank = True)
    
    
    date_added = models.DateTimeField(auto_now_add = True)
    
    
    
    
    def __str__(self):
        return self.title
    
    
class Exercise(models.Model):
    name = models.CharField(max_length = 100)
    instructions = models.TextField()
    weight_progression_advice = models.TextField(blank = True)
    equipment = models.CharField(max_length =100,blank = True)
    category = models.CharField(max_length = 50)
    difficulty = models.CharField(max_length = 20)
    
    def __str__(self):
        return self.name
    
class VideoExercise(models.Model):
    video = models.ForeignKey(
        WorkoutVideo,
        on_delete=models.CASCADE,
        related_name='video_exercises'
    )
    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.CASCADE,
        related_name='video_exercises',
        null = True,
        blank = True
    )
    order = models.PositiveIntegerField(default=1)
    suggested_sets = models.PositiveIntegerField(default=3)
    suggested_reps = models.PositiveIntegerField(default=10)
    rest_seconds = models.PositiveIntegerField(default=60)

    def __str__(self):
        exercise_name = self.exercise.name if self.exercise else "No exercise assigned"
        return f"{self.video.title} - {self.exercise.name}"


class FitivityExercise(models.Model):
    activity = models.ForeignKey(
        Fitivity,
        on_delete = models.CASCADE,
        related_name = 'workout_exercises'
    )
    
    video_exercise = models.ForeignKey(
        VideoExercise,
        on_delete = models.CASCADE,
        related_name = 'fitivity_workouts'
    )
    order= models.PositiveIntegerField(default = 1)
    suggested_sets= models.PositiveIntegerField(default = 3)
    suggested_reps= models.PositiveIntegerField(default = 10)
    rest_seconds = models.PositiveIntegerField(default = 30)

    def __str__(self):
        return f"{self.activity.name} - {self.video_exercise.exercise.name}"

    

class WorkoutTask(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete = models.CASCADE,related_name = 'workout_tasks')
    activity = models.ForeignKey('Fitivity',on_delete= models.CASCADE,related_name = 'workout_tasks')
    scheduled_date = models.DateField()
    is_completed = models.BooleanField(default = False)
    
    
    def __str__(self):
        return f"{self.user} - {self.activity}"





# Create your models here.
