from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from datetime import date, timedelta
from .models import UserProfile, Workout, Progress, ProteinLog, XP_PER_WORKOUT, RANK_THRESHOLDS
from .forms import RegisterForm, LoginForm, ProfileForm, ProgressForm, ProteinLogForm


# ─── Workout Plan Templates ────────────────────────────────────────────────────

BULK_PLAN = [
    {
        'name': 'Push Day — Chest, Shoulder & Triceps',
        'type': 'Strength',
        'description': 'Heavy compound pressing movements to build upper body mass.',
        'exercises': 'Bench Press 4x8 | Overhead Press 3x8 | Incline Dumbbell Press 3x10 | Lateral Raises 3x15 | Tricep Dips 3x12 | Cable Pushdowns 3x15',
    },
    {
        'name': 'Pull Day — Back & Biceps',
        'type': 'Strength',
        'description': 'Pulling movements to build a thick back and strong biceps.',
        'exercises': 'Deadlift 4x5 | Pull-Ups 4x8 | Barbell Rows 3x8 | Cable Rows 3x10 | Face Pulls 3x15 | Barbell Curls 3x12',
    },
    {
        'name': 'Leg Day — Quads, Hamstrings & Glutes',
        'type': 'Strength',
        'description': 'Lower body compound work for overall power and mass.',
        'exercises': 'Squat 4x8 | Romanian Deadlift 3x10 | Leg Press 3x12 | Leg Curl 3x12 | Calf Raises 4x20 | Lunges 3x12',
    },
    {
        'name': 'Rest Day — Active Recovery',
        'type': 'Recovery',
        'description': 'Full rest or light stretching. Muscles grow during recovery.',
        'exercises': 'Light Walk 20 min | Full Body Stretch 15 min | Foam Rolling | Mobility Work',
    },
]

CUT_PLAN = [
    {
        'name': 'Morning Walk — Low Intensity Cardio',
        'type': 'Cardio',
        'description': 'Fasted low-intensity cardio burns fat without muscle loss.',
        'exercises': 'Brisk Walk 45 min | Heart Rate 60-70% Max | Incline Treadmill optional | 10 min cool-down stretch',
    },
    {
        'name': 'Cardio Blast — Cycle & Row',
        'type': 'Cardio',
        'description': 'Steady state cardio to torch calories and improve endurance.',
        'exercises': 'Stationary Bike 20 min | Rowing Machine 15 min | Stair Climber 10 min | Jump Rope 5 min',
    },
    {
        'name': 'Full Body Strength — Fat Burn Focus',
        'type': 'Strength + Cardio',
        'description': 'Compound lifts with minimal rest to keep heart rate elevated.',
        'exercises': 'Squat 3x12 | Push-Ups 3x15 | Dumbbell Rows 3x12 | Shoulder Press 3x12 | Lunges 3x12 | Plank 3x45s',
    },
    {
        'name': 'HIIT — High Intensity Interval Training',
        'type': 'HIIT',
        'description': 'Short bursts of max effort followed by brief rest. Maximum calorie burn.',
        'exercises': 'Burpees 30s on/15s off x8 | Sprint Intervals 20s on/40s off x10 | Box Jumps 3x10 | Mountain Climbers 3x30s | Battle Ropes 4x20s',
    },
]

MAINTAIN_PLAN = [
    {
        'name': 'Mixed Fitness — Upper Body & Cardio',
        'type': 'Mixed',
        'description': 'Balanced upper body training combined with moderate cardio.',
        'exercises': 'Push-Ups 3x15 | Pull-Ups 3x10 | Dumbbell Press 3x12 | Jogging 20 min | Core Circuit 3 rounds',
    },
    {
        'name': 'Mixed Fitness — Lower Body & Flexibility',
        'type': 'Mixed',
        'description': 'Lower body strength and mobility to maintain functional fitness.',
        'exercises': 'Squat 3x12 | Lunges 3x10 | Calf Raises 3x20 | Yoga Flow 20 min | Hip Flexor Stretch | Hamstring Stretch',
    },
    {
        'name': 'Active Recovery — Yoga & Mobility',
        'type': 'Recovery',
        'description': 'Active rest day to improve flexibility and reduce soreness.',
        'exercises': 'Sun Salutation x5 | Downward Dog | Pigeon Pose | Cat-Cow | Child Pose | Shoulder Rolls | Deep Breathing 5 min',
    },
    {
        'name': 'Functional Training — Full Body',
        'type': 'Functional',
        'description': 'Real-world movement patterns to maintain overall fitness.',
        'exercises': 'Kettlebell Swings 3x15 | TRX Rows 3x12 | Farmers Walk 3x30m | Box Step-Ups 3x12 | Plank Variations 3x45s | Jump Rope 5 min',
    },
]


# ─── Muscle-Gain Split Plans (Lean / Bulk / Weight-Gain) ───────────────────────
# Three difficulty tiers. BEGINNER and INTERMEDIATE follow the classic
# 1-muscle-per-day "bro split": Chest → Back → Shoulders → Triceps → Biceps →
# Legs → Rest. FINAL_BOSS is the heavy tier that trains two muscle groups a day.
# Each list has 7 entries so it tiles cleanly across the 28-day plan (4 weeks).

BEGINNER_SPLIT = [
    {
        'name': 'Day 1 — Chest',
        'type': 'Strength',
        'description': 'Easy chest day. Learn the movements and build a base with light weight and clean form.',
        'exercises': 'Push-Ups 3x10 | Incline Dumbbell Press 3x10 | Flat Dumbbell Press 3x10 | Chest Fly Machine 3x12 | Knee Push-Ups 2x15',
    },
    {
        'name': 'Day 2 — Back',
        'type': 'Strength',
        'description': 'Beginner back day. Focus on feeling the lats work with controlled reps.',
        'exercises': 'Lat Pulldown 3x10 | Seated Cable Row 3x10 | One-Arm Dumbbell Row 3x10 | Assisted Pull-Ups 3x8 | Back Extension 2x12',
    },
    {
        'name': 'Day 3 — Shoulders',
        'type': 'Strength',
        'description': 'Build round, healthy shoulders with light presses and raises.',
        'exercises': 'Dumbbell Shoulder Press 3x10 | Lateral Raises 3x12 | Front Raises 3x12 | Rear Delt Fly 3x12 | Dumbbell Shrugs 3x15',
    },
    {
        'name': 'Day 4 — Triceps',
        'type': 'Strength',
        'description': 'Isolate the triceps to grow bigger arms. Keep elbows tucked.',
        'exercises': 'Tricep Rope Pushdown 3x12 | Overhead Dumbbell Extension 3x12 | Bench Dips 3x10 | Close-Grip Push-Ups 2x12',
    },
    {
        'name': 'Day 5 — Biceps',
        'type': 'Strength',
        'description': 'Curl day. Slow negatives and a full squeeze at the top.',
        'exercises': 'Dumbbell Curl 3x12 | Hammer Curl 3x12 | Cable Curl 3x12 | Concentration Curl 2x12',
    },
    {
        'name': 'Day 6 — Legs (Full Leg)',
        'type': 'Strength',
        'description': 'Full lower-body day. Never skip leg day, Hunter.',
        'exercises': 'Bodyweight Squat 3x15 | Leg Press 3x12 | Leg Curl 3x12 | Leg Extension 3x12 | Standing Calf Raise 3x20 | Walking Lunge 2x12',
    },
    {
        'name': 'Day 7 — Rest',
        'type': 'Recovery',
        'description': 'Full rest. Muscle is built while you recover — eat, hydrate and sleep.',
        'exercises': 'Light Walk 20 min | Full Body Stretch 15 min | Foam Rolling | Hydrate & Sleep 8h',
    },
]

INTERMEDIATE_SPLIT = [
    {
        'name': 'Day 1 — Chest',
        'type': 'Strength',
        'description': 'Higher-volume chest day with barbell pressing for real mass.',
        'exercises': 'Barbell Bench Press 4x8 | Incline Barbell Press 4x10 | Dumbbell Fly 3x12 | Cable Crossover 3x15 | Weighted Dips 3x10 | Push-Up Burnout 2xFailure',
    },
    {
        'name': 'Day 2 — Back',
        'type': 'Strength',
        'description': 'Heavy pulling. Deadlift drives total back thickness and width.',
        'exercises': 'Deadlift 4x6 | Pull-Ups 4x8 | Barbell Row 4x10 | Lat Pulldown 3x12 | Seated Cable Row 3x12 | Face Pulls 3x15',
    },
    {
        'name': 'Day 3 — Shoulders',
        'type': 'Strength',
        'description': 'Press heavy, then blast the side delts for that capped look.',
        'exercises': 'Overhead Barbell Press 4x8 | Arnold Press 3x10 | Lateral Raises 4x15 | Rear Delt Fly 3x15 | Upright Row 3x12 | Barbell Shrugs 4x15',
    },
    {
        'name': 'Day 4 — Triceps',
        'type': 'Strength',
        'description': 'Compound + isolation triceps work for thick horseshoe arms.',
        'exercises': 'Close-Grip Bench Press 4x10 | Skull Crushers 3x12 | Rope Pushdown 4x15 | Overhead Cable Extension 3x12 | Diamond Push-Ups 3x15',
    },
    {
        'name': 'Day 5 — Biceps',
        'type': 'Strength',
        'description': 'Curl from every angle. Finish with 21s to fully fry the biceps.',
        'exercises': 'Barbell Curl 4x10 | Incline Dumbbell Curl 3x12 | Hammer Curl 4x12 | Preacher Curl 3x12 | Cable Curl 3x15 | 21s 2 Sets',
    },
    {
        'name': 'Day 6 — Legs (Full Leg)',
        'type': 'Strength',
        'description': 'Demanding full-leg session. Quads, hamstrings, glutes and calves.',
        'exercises': 'Barbell Squat 4x8 | Romanian Deadlift 4x10 | Leg Press 4x12 | Leg Curl 3x12 | Leg Extension 3x15 | Standing Calf Raise 4x20 | Walking Lunge 3x14',
    },
    {
        'name': 'Day 7 — Rest',
        'type': 'Recovery',
        'description': 'Active recovery. Move, stretch and refuel to grow stronger.',
        'exercises': 'Recovery Walk 30 min | Mobility Flow 20 min | Foam Rolling 10 min | Deep Stretch | Sleep 8h',
    },
]

FINAL_BOSS_SPLIT = [
    {
        'name': 'Day 1 — Chest + Triceps',
        'type': 'Strength',
        'description': 'BOSS push day. Heavy presses paired with brutal triceps volume.',
        'exercises': 'Barbell Bench Press 5x5 | Incline Dumbbell Press 4x8 | Weighted Dips 4x8 | Cable Crossover 4x15 | Close-Grip Bench 4x8 | Skull Crushers 4x12 | Rope Pushdown 3xFailure',
    },
    {
        'name': 'Day 2 — Back + Biceps',
        'type': 'Strength',
        'description': 'BOSS pull day. Maximal back work then heavy curls to failure.',
        'exercises': 'Deadlift 5x5 | Weighted Pull-Ups 4x6 | Pendlay Row 4x8 | T-Bar Row 4x10 | Barbell Curl 4x8 | Incline Curl 4x12 | Hammer Curl 3xFailure',
    },
    {
        'name': 'Day 3 — Shoulders + Traps',
        'type': 'Strength',
        'description': 'BOSS delt day. Overhead power plus drop-set lateral raises.',
        'exercises': 'Standing Overhead Press 5x5 | Push Press 4x6 | Arnold Press 4x10 | Lateral Raise Dropset 4x20 | Rear Delt Fly 4x15 | Heavy Barbell Shrugs 5x15 | Upright Row 3x12',
    },
    {
        'name': 'Day 4 — Legs + Calves',
        'type': 'Strength',
        'description': 'BOSS leg day. The one that separates hunters from monarchs.',
        'exercises': 'Back Squat 5x5 | Front Squat 4x8 | Romanian Deadlift 4x8 | Leg Press 4x15 | Walking Lunge 4x20 | Leg Curl 4x12 | Standing Calf Raise 5x25 | Seated Calf Raise 4x20',
    },
    {
        'name': 'Day 5 — Chest + Back (Power)',
        'type': 'Strength',
        'description': 'BOSS upper-power day. Antagonist supersets for a massive pump.',
        'exercises': 'Incline Barbell Press 5x5 | Weighted Dips 4x10 | Barbell Row 5x5 | Weighted Pull-Ups 4x8 | Cable Crossover + Lat Pulldown Superset 4x15 | Dumbbell Pullover 3x12',
    },
    {
        'name': 'Day 6 — Arms + Core (Annihilation)',
        'type': 'Strength',
        'description': 'BOSS arm + core finisher. Pump the arms and forge an iron core.',
        'exercises': 'EZ-Bar Curl 5x8 | Close-Grip Bench 5x8 | Preacher Curl 4x12 | Overhead Extension 4x12 | Hanging Leg Raise 4x15 | Cable Crunch 4x20 | Plank 4x60s | Hammer Curl Dropset 3xFailure',
    },
    {
        'name': 'Day 7 — Rest (Boss Recovery)',
        'type': 'Recovery',
        'description': 'Mandatory deload day. Even the final boss must recover to dominate.',
        'exercises': 'Sauna / Hot Bath | Mobility 25 min | Foam Roll Full Body | 3L Water | Sleep 9h | Refeed Meal',
    },
]

# Map difficulty tier → split plan.
LEVEL_PLANS = {
    'beginner': BEGINNER_SPLIT,
    'intermediate': INTERMEDIATE_SPLIT,
    'final_boss': FINAL_BOSS_SPLIT,
}


def _assign_workouts(user, profile):
    """Generate 4 weeks (28 days) of workouts starting from today.

    The muscle-gain difficulty tier (workout_level) selects the training split.
    If no tier is set, fall back to the legacy goal-based plan.
    """
    Workout.objects.filter(user=user).delete()
    plan = LEVEL_PLANS.get(profile.workout_level)
    if not plan:
        plan = {'bulk': BULK_PLAN, 'cut': CUT_PLAN, 'maintain': MAINTAIN_PLAN}.get(profile.fitness_goal, MAINTAIN_PLAN)
    today = date.today()
    workouts = []
    for i in range(28):
        day = today + timedelta(days=i)
        template = plan[i % len(plan)]
        workouts.append(Workout(
            user=user,
            workout_name=template['name'],
            workout_type=template['type'],
            description=template['description'],
            exercises=template['exercises'],
            date=day,
            status='pending',
        ))
    Workout.objects.bulk_create(workouts)


# ─── Views ─────────────────────────────────────────────────────────────────────

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    features = [
        ('🏋️', 'Smart Workout Plans', 'Auto-generated 28-day training plans tailored to your goal — Bulk, Cut, or Maintain.'),
        ('📊', 'BMI & Calorie Analysis', 'Precise BMI calculation and daily calorie targets using the Mifflin-St Jeor formula.'),
        ('🏆', 'Rank Progression', 'Complete workouts to earn XP and rise from E-Rank to legendary S-Rank Hunter status.'),
    ]
    ranks = [
        ('E', 'E-Rank', '#808080', 0),
        ('D', 'D-Rank', '#4CAF50', 10),
        ('C', 'C-Rank', '#2196F3', 25),
        ('B', 'B-Rank', '#9C27B0', 50),
        ('A', 'A-Rank', '#FF9800', 100),
        ('S', 'S-Rank', '#00e5ff', 200),
    ]
    return render(request, 'fitness/home.html', {'features': features, 'ranks': ranks})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        full_name = form.cleaned_data['full_name']
        parts = full_name.split(' ', 1)
        user.first_name = parts[0]
        user.last_name = parts[1] if len(parts) > 1 else ''
        user.email = form.cleaned_data['email']
        user.set_password(form.cleaned_data['password'])
        user.save()
        login(request, user)
        messages.success(request, f'Welcome, {user.first_name}! Complete your profile to begin your training.')
        return redirect('profile')
    return render(request, 'fitness/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'Welcome back, {user.first_name or user.username}! System access granted.')
        return redirect('dashboard')
    return render(request, 'fitness/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'System session terminated. See you next time, Hunter.')
    return redirect('home')


@login_required
def dashboard(request):
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        messages.warning(request, 'Please complete your profile to unlock your dashboard.')
        return redirect('profile')

    total_workouts = Workout.objects.filter(user=request.user).count()
    completed_workouts = Workout.objects.filter(user=request.user, status='completed').count()
    completion_pct = round((completed_workouts / total_workouts * 100) if total_workouts else 0, 1)

    # streak calculation
    streak = 0
    check_date = date.today()
    for _ in range(365):
        w = Workout.objects.filter(user=request.user, date=check_date, status='completed').first()
        if w:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    progress_records = list(Progress.objects.filter(user=request.user).order_by('date'))
    upcoming = Workout.objects.filter(user=request.user, date__gte=date.today(), status='pending').first()
    rank = profile.get_rank()
    xp_progress = profile.get_xp_progress()
    protein = profile.protein_progress()
    protein_form = ProteinLogForm()

    return render(request, 'fitness/dashboard.html', {
        'profile': profile,
        'completed_workouts': completed_workouts,
        'total_workouts': total_workouts,
        'completion_pct': completion_pct,
        'streak': streak,
        'progress_records': progress_records,
        'upcoming': upcoming,
        'rank': rank,
        'xp_progress': xp_progress,
        'protein': protein,
        'protein_form': protein_form,
        'today': date.today(),
    })


@login_required
def profile_view(request):
    instance = UserProfile.objects.filter(user=request.user).first()
    form = ProfileForm(request.POST or None, instance=instance)
    if request.method == 'POST' and form.is_valid():
        profile = form.save(commit=False)
        profile.user = request.user
        profile.save()
        _assign_workouts(request.user, profile)
        messages.success(request, 'Profile saved! Your 28-day mission plan has been generated.')
        return redirect('dashboard')
    return render(request, 'fitness/profile.html', {'form': form, 'profile': instance})


@login_required
def workout_plan(request):
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        messages.warning(request, 'Complete your profile first to get a workout plan.')
        return redirect('profile')
    workouts = Workout.objects.filter(user=request.user, date__gte=date.today()).order_by('date')[:14]
    return render(request, 'fitness/workout_plan.html', {'workouts': workouts, 'profile': profile})


@login_required
def complete_workout(request, workout_id):
    workout = get_object_or_404(Workout, id=workout_id, user=request.user)
    workout.status = 'completed'
    workout.save()

    profile = request.user.profile
    old_level = profile.get_level()
    old_rank = profile.get_rank()

    profile.add_xp(XP_PER_WORKOUT)

    new_level = profile.get_level()
    new_rank = profile.get_rank()

    rank_letters = [r[1] for r in RANK_THRESHOLDS]
    rank_up = rank_letters.index(new_rank['letter']) > rank_letters.index(old_rank['letter'])
    level_up = new_level > old_level

    if rank_up:
        profile.last_rank_letter = new_rank['letter']
        profile.save(update_fields=['last_rank_letter'])
        request.session['celebration'] = {
            'type': 'rankup',
            'xp_gained': XP_PER_WORKOUT,
            'level': new_level,
            'rank_letter': new_rank['letter'],
            'rank_name': new_rank['name'],
            'rank_color': new_rank['color'],
            'workout_name': workout.workout_name,
        }
        messages.success(request, f'Mission complete: "{workout.workout_name}" — +{XP_PER_WORKOUT} XP! RANK UP to {new_rank["name"]}!')
    elif level_up:
        request.session['celebration'] = {
            'type': 'levelup',
            'xp_gained': XP_PER_WORKOUT,
            'level': new_level,
            'workout_name': workout.workout_name,
        }
        messages.success(request, f'Mission complete: "{workout.workout_name}" — +{XP_PER_WORKOUT} XP! LEVEL UP to Lv.{new_level}!')
    else:
        request.session['celebration'] = {
            'type': 'xp',
            'xp_gained': XP_PER_WORKOUT,
            'level': new_level,
            'workout_name': workout.workout_name,
        }
        messages.success(request, f'Mission complete: "{workout.workout_name}" — +{XP_PER_WORKOUT} XP gained!')

    return redirect('workout_plan')


@login_required
def workout_history(request):
    workouts = Workout.objects.filter(user=request.user).order_by('-date')
    completed = workouts.filter(status='completed').count()
    total = workouts.count()
    pct = round((completed / total * 100) if total else 0, 1)
    return render(request, 'fitness/workout_history.html', {
        'workouts': workouts, 'completed': completed, 'total': total, 'pct': pct,
    })


@login_required
@require_POST
def log_protein(request):
    grams = None
    quick = request.POST.get('quick_grams')
    if quick:
        try:
            grams = float(quick)
        except ValueError:
            grams = None
    else:
        form = ProteinLogForm(request.POST)
        if form.is_valid():
            grams = form.cleaned_data['grams']

    if grams and grams > 0:
        log, _ = ProteinLog.objects.get_or_create(user=request.user, date=date.today())
        log.grams += grams
        log.save()
        messages.success(request, f'+{grams:.0f}g protein logged. Keep fueling, Hunter!')
    else:
        messages.warning(request, 'Enter a valid protein amount.')

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or 'dashboard'
    return redirect(next_url)


@login_required
def progress_tracker(request):
    form = ProgressForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        prog = form.save(commit=False)
        prog.user = request.user
        prog.save()
        try:
            profile = request.user.profile
            profile.weight = prog.weight
            profile.save()
        except UserProfile.DoesNotExist:
            pass
        messages.success(request, f'Weight {prog.weight} kg logged! Keep pushing, Hunter.')
        return redirect('progress')

    records = list(Progress.objects.filter(user=request.user).order_by('date'))
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = None

    weight_change = None
    if len(records) >= 2:
        weight_change = round(records[-1].weight - records[0].weight, 1)

    return render(request, 'fitness/progress.html', {
        'form': form,
        'records': records,
        'profile': profile,
        'weight_change': weight_change,
    })
