from django.contrib import admin
from django.utils.html import format_html
from .models import Fitivity,WorkoutVideo,Exercise,VideoExercise,FitivityExercise,WorkoutTask
from .video_processing import extract_video_frames
from django.contrib import messages
from Users.gemini_service import analyze_and_save_workout
from django.urls import reverse


class FitivityExerciseInline(admin.TabularInline):
    model = FitivityExercise
    extra = 1
    
    fields = [
        'video_exercise',
        'order',
        'suggested_sets',
        "suggested_reps",
        'rest_seconds',
    ]
@admin.register(Fitivity)
class FitivityAdmin(admin.ModelAdmin):
    readonly_fields = ['video_preview']
    inlines = [FitivityExerciseInline]
    
    fields = [
        'name',
        'description',
        'category',
        'difficulty',
        'location',
        'duration_minutes',
        'video_url',
        'video_preview',
         
    ]
    
    def video_preview(self,obj):
        if not obj or not obj.video_url:
            return "Add a Youtube URL to preview the video."
        
        video_id = None
        
        from urllib.parse import urlparse,parse_qs
        parsed_url = urlparse(obj.video_url)
        
        if parsed_url.hostname in ['youtu.be','www.youtu.be']:
            video_id = parsed_url.path.lstrip('/')
            
        elif parsed_url.hostname in [
            'youtube.com','www.youtube.com','m.youtube.com'
        ]:
            if parsed_url.path == "/watch":
                video_id = parse_qs(parsed_url.query).get('v',[''])[0]
                
            elif parsed_url.path.startswith(('/embed/','/shorts/')):
                video_id = parsed_url.path.split('/')[2]
                
                
        if not video_id:
            return 'Invalid Youtube URL'
        
        return format_html(
    '<iframe width="400" height="225" '
    'src="https://www.youtube.com/embed/{}" '
    'referrerpolicy="strict-origin-when-cross-origin" '
    'allow="accelerometer; autoplay; clipboard-write; '
    'encrypted-media; gyroscope; picture-in-picture; web-share" '
    'allowfullscreen></iframe>',
    video_id
)

    video_preview.short_description = "Workout Video Preview"



class VideoExerciseInline(admin.TabularInline):
    model = VideoExercise
    extra = 1
    
    fields = [
        'exercise',
        'order',
        'suggested_sets',
        'suggested_reps',
        'rest_seconds',
    ]
    

def extract_frames_action(modeladmin,request,queryset):
    for video in queryset:
        extract_video_frames(video)
        video.analysis_status = "Processing"
        video.save()
    
    modeladmin.message_user(
        request,
        "Video frames extracted successfully",
        messages.SUCCESS
    )

@admin.action(description = "Analyse selected Video with Gemini")
def analyze_with_gemini(modeladmin,request,queryset):
    for video in queryset:
        try:
            analyze_and_save_workout(video)
            modeladmin.message_user(
                request,
                f"Successfully analysed:{video.title}"
            
            )
        except Exception as e:
            modeladmin.message_user(
                request,
                f"failed to analyse{video.title}: {e}",
                level = "error"
            )
              
    
@admin.register(WorkoutVideo)
class WorkoutVideoAdmin(admin.ModelAdmin):
    inlines = [VideoExerciseInline]
    actions = [extract_frames_action,analyze_with_gemini]
    
    readonly_fields = [
        "frame_preview_link",
        "video_preview",
        
        ]
    class Media:
        js = ('users/js/workout_video_timeline.js',)
            
    fields = [
        'title',
        'video_url',
        'video_file',
        'video_preview',
        'start_time',
        'end_time',
        'analysis_status',
        'ai_analysis',
        'frame_preview_link',
            
    ]
    
    def video_preview(self,obj):
        if not obj or not obj.pk or not obj.video_file:
            return "Upload and save a video to preview it. "
        
        return format_html(
            '''
        <div>
            <video id="workout-video-preview"
                   width="280"
                   controls>
                <source src="{}" type="video/mp4">
                Your browser does not support video playback.
            </video>

            <p>
                Current position:
                <span id="current-video-time">0.00</span> seconds
            </p>

            <button type="button" id="set-start-time">
                Set Start
            </button>

            <button type="button" id="set-end-time">
                Set End
            </button>
        </div>
        ''',
        obj.video_file.url
            
            
        )
    
    video_preview.short_description = "Video Preview"
    
    def frame_preview_link(self,obj):
        if not obj or not obj.pk:
            return "Save the video first to view extracted frames."
        
        return format_html(
            '<a href = "{}"> View Extracted Frames </a>',
            reverse('frame_preview', args = [obj.id])
            
        )
    frame_preview_link.short_description = "Frame Preview"
    
    

admin.site.register(Exercise)
admin.site.register(VideoExercise)

@admin.register(WorkoutTask)
class WorkTaskAdmin(admin.ModelAdmin):
    list_display = ('user','activity','scheduled_date','is_completed')
    list_filter = ('is_completed','scheduled_date')


# Register your models here.
