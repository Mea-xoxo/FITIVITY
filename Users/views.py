from django.shortcuts import render,redirect,get_object_or_404
from .forms import UserProfileForm,RegistrationForm,PreferenceForm
from .models import UserProfile,Fitivity,WorkoutTask,WorkoutVideo,Exercise,VideoExercise
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login,logout
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q,Count,Sum
from datetime import date,timedelta
from urllib.parse import urlparse,parse_qs
from .video_processing import get_video_frames
from django.http import FileResponse,Http404
from pathlib import Path
from .gemini_service import analyze_workout_frames 
from django.contrib import messages
import json



#adding a homepage
def home(request):
    return render(request,'users/home.html')
    
@login_required
def onboarding(request):
    step = request.GET.get('step','1')
    if step == '1':
        fields = ['fitness_goal']
    elif step == "2":
        fields = ['workout_location']
    
    elif step == '3':
        fields = ['fitness_level']
        
    elif step == '4':
        fields = ['age','sex','weight']
    if request.method == "POST":
        form = UserProfileForm(request.POST)
        form.fields = {
            field:form.fields[field]
            for field in fields
        }
        if form.is_valid():
            
            for field in fields:
                request.session[field] = form.cleaned_data[field]
            if step == "4":
                required_steps =[
                    'fitness_goal',
                    'workout_location',
                    'fitness_level',
                ]
                if not all(field in request.session for field in required_steps):
                    return redirect('onboarding')
                
                
                UserProfile.objects.update_or_create(
                    user =request.user,
                    defaults={
                        'fitness_goal' : request.session['fitness_goal'],
                        'workout_location' : request.session['workout_location'],
                        'fitness_level' :request.session['fitness_level'],
                        'age' : request.session['age'],
                        'sex' : request.session['sex'],
                        'weight' :request.session['weight']
                    }
                    
                    
                )
                for field in [
                    'fitness_goal',
                    'workout_location',
                    'fitness_level',
                    'age',
                    'sex',
                    'weight',
                ]:
                    request.session.pop(field, None)

                return redirect('dashboard')
            
            else:
                next_step = int(step) + 1
                return redirect(f'/onboarding/?step={next_step}')
    
    else:
        form = UserProfileForm()
        form.fields = {
            field:form.fields[field]
            for field in fields
        }
    
    return render(request,'users/onboarding.html',{'form':form})
      

@ensure_csrf_cookie
def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        
        if form.is_valid():
            user = form.save()
            login(request,user)
            return redirect('login')
    
    else:
        form = RegistrationForm()
        
    return render(request,'users/register.html',{'form':form})


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request,data = request.POST)
        
        if form.is_valid():
            user = form.get_user()
            login(request,user)
            if hasattr(user,'userprofile'):
                return redirect('dashboard')
            else:
                return redirect('onboarding')
    else:
        
        form = AuthenticationForm()
        
    
    return render(request,'users/login.html',{'form':form})



def get_youtube_embed_url(url):
    if not url:
        return ''
    
    parsed_url = urlparse(url)
    video_id = ''
    
    if parsed_url.hostname in ['youtu.be','www.youtu.be']:
        video_id = parsed_url.path.Istrip('/')
    
    elif parsed_url.hostname in ['youtube.com','www.youtube.com','m.youtube.com']:
        if parsed_url.path == '/watch':
            video_id = parse_qs(parsed_url.query).get('v',[''])[0]
        elif parsed_url.path.startswith(('/embed/','/shorts/')):
            video_id = parsed_url.path.split('/')[2]
        
    if video_id:
        return f'https://www.youtube.com/embed/{video_id}'
    
    
    return ''

@login_required
def dashboard(request):
    profile = request.user.userprofile
    
    for activity in Fitivity.objects.all():
        activity.embed_url = get_youtube_embed_url(activity.video_url)

    difficulty_map = {
        'easy': 'Easy',
        'easy & steady': 'Easy',
        'moderate': 'Moderate',
        'moderate challenge': 'Moderate',
        'push': 'Hard',
        'push me': 'Hard',
    }

    goal_map = {
        'stronger': ['Strength'],
        'fitness': ['General Fitness', 'Cardio'],
        'healthier': ['General Fitness', 'Cardio'],
        'transform': ['Strength', 'General Fitness', 'Cardio'],
        'yoga': ['Yoga'],
        'physiotherapy': ['PhysioTherapy', 'Mobility', 'Recovery'],
    }

    location_synonyms = {
        'outdoors': ['outdoors', 'outside', 'outdoor'],
        'outside': ['outdoors', 'outside', 'outdoor'],
        'home': ['home', 'indoor', 'indoors'],
        'gym': ['gym', 'fitness center'],
    }

    fitness_level = profile.fitness_level.strip().lower()
    workout_location = profile.workout_location.strip().lower()
    fitness_goal = profile.fitness_goal.strip().lower()

    difficulty = difficulty_map.get(fitness_level)
    target_categories = goal_map.get(
        fitness_goal, [profile.fitness_goal]
    )
    matched_locations = location_synonyms.get(
        workout_location, [workout_location]
    )

    activities = Fitivity.objects.none()

    if difficulty:
        location_query = Q()
        for loc in matched_locations:
            location_query |= Q(location__iexact=loc)

        category_query = Q()
        for cat in target_categories:
            category_query |= Q(category__iexact=cat)

        activities = Fitivity.objects.filter(
            location_query,
            category_query,
            difficulty__iexact=difficulty
        )

    today_tasks = WorkoutTask.objects.filter(
        user=request.user,
        scheduled_date=date.today()
    )

    if not today_tasks.exists():
        for activity in activities[:3]:
            WorkoutTask.objects.create(
                user=request.user,
                activity=activity,
                scheduled_date=date.today()
            )
        
            
        today_tasks = WorkoutTask.objects.filter(
            user=request.user,
            scheduled_date=date.today()
        )
        
    recommended_workouts = activities.exclude(
        id__in = today_tasks.values_list('activity_id',flat = True)
    )[:3]
    print("Matching workouts:", activities.count())
    print("Today's workouts:", today_tasks.count())
    print("Recommended workouts:", recommended_workouts.count())
        
    daily_target = today_tasks.count()
        
    daily_completed = today_tasks.filter(
        is_completed = True
    ).count()
        
    daily_remaining = max(daily_target - daily_completed, 0)
        
    today = date.today()
        
    week_start = today - timedelta(days= today.weekday())
    weekly_tasks = WorkoutTask.objects.filter(
            user = request.user,
            scheduled_date__gte = week_start,
            scheduled_date__lte = today,
            is_completed = True
        )
    weekly_workouts = weekly_tasks.count()
    weekly_minutes = weekly_tasks.aggregate(
            total = Sum('activity__duration_minutes')
        )['total'] or 0
        
    month_start = today.replace(day = 1)
        
    monthly_tasks = WorkoutTask.objects.filter(
            user = request.user,
            scheduled_date__gte = month_start,
            scheduled_date__lte = today,
            is_completed = True
        )
        
    monthly_workouts = monthly_tasks.count()
    monthly_minutes = monthly_tasks.aggregate(
            total = Sum('activity__duration_minutes')
        )['total'] or 0
        
    active_days = monthly_tasks.values(
            'scheduled_date'
        ).distinct().count()
        
    recent_workouts = WorkoutTask.objects.filter(
            user = request.user,
            is_completed = True
        ).select_related('activity').order_by(
            '-scheduled_date'
        )[:5]
        
        
        
    for activity in activities:
        activity.embed_url = get_youtube_embed_url(activity.video_url)
        
        
    for task in today_tasks:
        task.activity.embed_url = get_youtube_embed_url(
            task.activity.video_url 
        )
    return render(request, 'users/dashboard.html', {
        'profile': profile,
        'activities': activities,
        'today_tasks': today_tasks,
        
        'daily_target':daily_target,
        'daily_completed': daily_completed,
        
        'weekly_workouts' : weekly_workouts,
        'weekly_minutes': weekly_minutes,
        
        'monthly_workouts':monthly_workouts,
        'monthly_minutes': monthly_minutes,
        'active_days':active_days,
        
        'recent_workouts':recent_workouts,
        
        'daily_remaining' :daily_remaining,
        'recommended_workouts': recommended_workouts
    })


@login_required
def edit_preferences(request):
    profile = request.user.userprofile
    
    if request.method == "POST":
        form = PreferenceForm(request.POST,instance = profile)
        if form.is_valid():
            form.save()
            messages.success(request,"Preferences updated!")
            
            WorkoutTask.objects.filter(
                user = request.user,
                scheduled_date = date.today(),
                is_completed = False,
            ).delete()
            return redirect('dashboard')
    else:
        form = PreferenceForm(instance=profile)
    return render(request,'users/edit_preferences.html',{'form':form})
            
    


@login_required
def workout_session(request,activity_id):
    activity = get_object_or_404(Fitivity,id =activity_id)
    
    task,created = WorkoutTask.objects.get_or_create(
        user = request.user,
        activity = activity,
        scheduled_date = date.today()
    )
    exercise_items = activity.workout_exercises.select_related(
        'video_exercise__video',
        'video_exercise__exercise'
    ).order_by('order')
    
    for item in exercise_items:
        video =item.video_exercise.video
        
        item.uploaded_video_url = (
            video.video_file.url if video.video_file else None
        )
        item.video_embed_url = None
        if video.video_url:
            parsed_url = urlparse(video.video_url)
            video_id = None
            
            if parsed_url.hostname in ['youtu.be','www.youtu.be']:
                video_id = parsed_url.path.lstrip('/')
            
            elif parsed_url.hostname in [
                'youtube.com','www.youtube.com','m.youtube.com'
            ]:
                if parsed_url.path == "/watch":
                    video_id = parse_qs(parsed_url.query).get('v',[''])[0]
                    
                elif parsed_url.path.startswith(('/embed/','/shorts/')):
                    video_id = parsed_url.path.split('/')[2]
                    
            if video_id:
                item.video_embed_url = (
                    f"https://www.youtube.com/embed/{video_id}"
                )
    
    
    return render(request,'users/workout_session.html',{
        'activity': activity,
        'task':task,
        'exercise_items':exercise_items,
    })

def frame_preview(request,video_id):
    video = get_object_or_404(WorkoutVideo,id = video_id)
    error = None
    
    
    if request.method == "POST" and request.POST.get('action') == 'save_analysis':
        video.ai_analysis = request.POST.get('edited_analysis','')
        video.save(update_fields =['ai_analysis'])
        
    elif request.method == "POST":
        selected_names = request.POST.getlist('selected_frames')
            
        if not selected_names:
            error = "Please Select at least one frame"
                
                
        else:
                all_frames = get_video_frames(video)
                
                selected_paths = [
                    frame for frame in all_frames
                    if Path(frame).name in selected_names
                ]
                
                video.analysis_status = "Processing"
                video.save(update_fields =['analysis_status'])
                
                try:
                    result = analyze_workout_frames(video,selected_paths)
                    
                    video.ai_analysis = json.dumps(result,indent = 4)
                    video.analysis_status = "Completed"
                    video.save(update_fields = ['ai_analysis','analysis_status'])
                
                except Exception as e:
                    video.analysis_status = 'Failed'
                    video.save(update_fields = ['analysis_status'])
                    error = str(e)
    
    frames = [
        {'name':Path(frame).name}
        for frame in get_video_frames(video)
    ]
    
    return render(
        request,
        'Users/frame_preview.html',
        {
            'error': error if request.method == "POST" and 'error' in locals() else None,
            'analysis':video.ai_analysis,
            'status': video.analysis_status,
            'video':video,
            'frames':frames
        }
    )
    
    
def approve_exercise(request,video_id):
    video = get_object_or_404(WorkoutVideo,id = video_id)
    
    if request.method == "POST":
        analysis = json.loads(video.ai_analysis)
        weight_advice = analysis.get('weight_progression_advice','')
        
        instructions = "\n".join(
            analysis['instructions']
        )
        
        exercise = Exercise.objects.create(
            name = analysis['exercise_name'],
            instructions = instructions,
            weight_progression_advice = weight_advice,
            equipment = analysis['equipment'],
            category = analysis['category'],
            difficulty = analysis['difficulty']
        )
        
        VideoExercise.objects.create(
            video = video,
            exercise = exercise
        )
        
        video.analysis_status = "Reviewed"
        video.save(update_fields =['analysis_status'])
        
    return redirect('frame_preview',video_id = video.id)
        
  

def frame_image(request,video_id,filename):
    video = get_object_or_404(WorkoutVideo,id = video_id)
    
    
    frame_path = next(
        (
            path for path in get_video_frames(video)
            if Path(path).name == filename     
        ),
        None
    )
    if frame_path is None:
        raise Http404("frame not found")
    
    return FileResponse(
        open(frame_path,'rb'),
        content_type = 'image/jpeg'
        
    )

    
@login_required
def complete_workout(request,activity_id):
    if request.method == "POST":
        activity = get_object_or_404(Fitivity,id =activity_id)
        
        task = WorkoutTask.objects.filter(
            user = request.user,
            activity = activity,
            scheduled_date = date.today()
        ).first()
        if task:
            task.is_completed = True
            task.save()
            messages.success(request,"Workout Complete! Wonderful")
    return redirect('dashboard')
        

        
def logout_view(request):
    logout(request)
    return redirect('login')



# Create your views here.
