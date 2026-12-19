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
            ('stronger','Get Stronger'),
            ('transform','Transform my ody'),
            ('fitness','Improve my Fitness'),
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
            ('Easy','Easy'),
            ('Intermediate',"Intermediate"),
            ('Hard',"Hard"),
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
            ('Easy',"Easy"),
            ('Intermediate',"Intermediate"),
            ('Hard',"Hard"),
        ]
    )
    
    fitness_goal = forms.ChoiceField(choices = [
        ('healthier','Feel healthier'),
        ('stronger','Get Stronger'),
        ('transform','Transform my body'),
        ('fitness','Improve my Fitness'),
        ('PhysioTherapy','Improve Mobility & Recovery'),
        ('Yoga','Yoga'),
                    
    ])
    
    workout_location = forms.ChoiceField(choices = [
        ('home','Home'),
        ('gym',"Gym"),
        ('outdoors',"Outdoors"),
    ])
    class Meta:
        model = UserProfile
        fields = ['fitness_level','workout_location','fitness_goal']