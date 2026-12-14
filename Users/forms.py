from django import forms
from .models import UserProfile
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username','password1','password2']

class UserProfileForm(forms.ModelForm):
    
    fitness_goal = forms.ChoiceField(
        choices = [
            ('healthier','Feel healthier'),
            ('stronger','Get stronger'),
            ('transform','Transform my body'),
            ('fitness','Improve my fitness'),
            ('PhysioTherapy','Improve Mobility & Recovery'),
            ('Yoga','Yoga'),
            
        ],
        widget = forms.RadioSelect
    )
    
    workout_location = forms.ChoiceField(
        choices = [
            ('home','Home'),
            ('gym','Gym'),
            ('outdoors','Outdoors'),
        ],
        widget = forms.RadioSelect
    )
    
    fitness_level = forms.ChoiceField(
        choices = [
            ('EASY','Easy & Steady'),
            ('Moderate',"Moderate Challenge"),
            ('push',"Push Me"),
        ],
        widget = forms.RadioSelect
    )
    
    class Meta:
        model = UserProfile
        fields = [
            "fitness_goal",
            'workout_location',
            'fitness_level',
            'age',
            'sex',
            'weight'
            
            
        ]
class PreferenceForm(forms.ModelForm):
    fitness_level = forms.ChoiceField(
        choices = [
            ('Easy',"Easy & Steady"),
            ('Moderate',"Moderate Challenge"),
            ('push',"Push Me"),
        ]
    )
    workout_location = forms.ChoiceField(choices = [
        ('home','Home'),
        ('gym',"Gym"),
        ('outdoors',"Outdoors"),
    ])
    
    fitness_goal = forms.ChoiceField(choices = [
        ('healthier','Feel healthier'),
        ('stronger','Get stronger'),
        ('transform','Transform my body'),
        ('fitness','Improve my fitness'),
        ('PhysioTherapy','Improve Mobility & Recovery'),
        ('Yoga','Yoga'),
                    
    ])
    
    class Meta:
        model = UserProfile
        fields = ['fitness_level','workout_location','fitness_goal']