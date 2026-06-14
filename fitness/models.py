from django.db import models
from django.contrib.auth.models import User
from datetime import date


GENDER_CHOICES = [
    ('male', 'Male'),
    ('female', 'Female'),
    ('other', 'Other'),
]

ACTIVITY_CHOICES = [
    ('sedentary', 'Sedentary (little/no exercise)'),
    ('light', 'Lightly Active (1–3 days/week)'),
    ('moderate', 'Moderately Active (3–5 days/week)'),
    ('very_active', 'Very Active (6–7 days/week)'),
    ('extra_active', 'Extra Active (athlete/physical job)'),
]

GOAL_CHOICES = [
    ('bulk', 'Gain Muscle (Bulking)'),
    ('cut', 'Lose Fat (Cutting)'),
    ('maintain', 'Maintain Weight'),
]

# ── Workout Difficulty Tier ─────────────────────────────────────────────────
# Drives which muscle-gain split the hunter trains on. Beginner & Intermediate
# follow a 1-muscle-per-day bro split; Final Boss trains two groups per day.
WORKOUT_LEVEL_CHOICES = [
    ('beginner', 'Beginner — 1 muscle/day (easy)'),
    ('intermediate', 'Intermediate — 1 muscle/day (higher volume)'),
    ('final_boss', 'Final Boss — 2 muscles/day (heavy)'),
]

STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('completed', 'Completed'),
]

RANK_THRESHOLDS = [
    (0,   'E', 'E-Rank Hunter',   '#808080'),
    (10,  'D', 'D-Rank Hunter',   '#4CAF50'),
    (25,  'C', 'C-Rank Hunter',   '#2196F3'),
    (50,  'B', 'B-Rank Hunter',   '#9C27B0'),
    (100, 'A', 'A-Rank Hunter',   '#FF9800'),
    (200, 'S', 'S-Rank Hunter',   '#00e5ff'),
]

# ── XP / Level System ───────────────────────────────────────────────────────
XP_PER_WORKOUT = 50      # XP awarded per completed workout
XP_PER_LEVEL = 100       # XP needed to advance one level

# ── Protein Goal (grams per kg of bodyweight) ───────────────────────────────
PROTEIN_FACTORS = {
    'bulk': 2.2,
    'cut': 2.0,
    'maintain': 1.8,
}


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    height = models.FloatField(help_text='Height in cm')
    weight = models.FloatField(help_text='Weight in kg')
    activity_level = models.CharField(max_length=20, choices=ACTIVITY_CHOICES)
    fitness_goal = models.CharField(max_length=10, choices=GOAL_CHOICES)
    workout_level = models.CharField(
        max_length=20, choices=WORKOUT_LEVEL_CHOICES, default='beginner',
        help_text='Difficulty tier of the muscle-gain training split',
    )
    bmi = models.FloatField(blank=True, null=True)
    calorie_requirement = models.FloatField(blank=True, null=True)
    protein_goal = models.FloatField(blank=True, null=True, help_text='Daily protein target in grams')
    xp = models.PositiveIntegerField(default=0, help_text='Total experience points earned')
    last_rank_letter = models.CharField(max_length=2, default='E', help_text='Most recently awarded rank, used to detect rank-ups')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def calculate_bmi(self):
        h_m = self.height / 100
        return round(self.weight / (h_m ** 2), 2)

    def bmi_category(self):
        bmi = self.bmi or self.calculate_bmi()
        if bmi < 18.5:
            return 'Underweight'
        elif bmi < 25:
            return 'Normal'
        elif bmi < 30:
            return 'Overweight'
        else:
            return 'Obese'

    def bmi_color(self):
        cat = self.bmi_category()
        return {'Underweight': '#2196F3', 'Normal': '#4CAF50',
                'Overweight': '#FF9800', 'Obese': '#f44336'}.get(cat, '#fff')

    def calculate_bmr(self):
        if self.gender == 'male':
            return 88.362 + (13.397 * self.weight) + (4.799 * self.height) - (5.677 * self.age)
        else:
            return 447.593 + (9.247 * self.weight) + (3.098 * self.height) - (4.330 * self.age)

    def calculate_calories(self):
        multipliers = {
            'sedentary': 1.2, 'light': 1.375, 'moderate': 1.55,
            'very_active': 1.725, 'extra_active': 1.9,
        }
        bmr = self.calculate_bmr()
        maintenance = bmr * multipliers.get(self.activity_level, 1.2)
        if self.fitness_goal == 'bulk':
            return round(maintenance + 300, 0)
        elif self.fitness_goal == 'cut':
            return round(maintenance - 500, 0)
        return round(maintenance, 0)

    def calculate_protein_goal(self):
        factor = PROTEIN_FACTORS.get(self.fitness_goal, 1.8)
        return round(self.weight * factor, 0)

    def save(self, *args, **kwargs):
        self.bmi = self.calculate_bmi()
        self.calorie_requirement = self.calculate_calories()
        self.protein_goal = self.calculate_protein_goal()
        super().save(*args, **kwargs)

    def get_rank(self):
        completed = Workout.objects.filter(user=self.user, status='completed').count()
        rank_letter = 'E'
        rank_name = 'E-Rank Hunter'
        rank_color = '#808080'
        for threshold, letter, name, color in RANK_THRESHOLDS:
            if completed >= threshold:
                rank_letter = letter
                rank_name = name
                rank_color = color
        return {'letter': rank_letter, 'name': rank_name, 'color': rank_color}

    # ── XP / Level helpers ──────────────────────────────────────────────────
    def get_level(self):
        """Hunter level derived from total XP. Level 1 starts at 0 XP."""
        return (self.xp // XP_PER_LEVEL) + 1

    def get_xp_progress(self):
        """Returns a dict describing progress toward the next level."""
        level = self.get_level()
        xp_into_level = self.xp % XP_PER_LEVEL
        pct = round((xp_into_level / XP_PER_LEVEL) * 100, 1)
        return {
            'level': level,
            'xp_total': self.xp,
            'xp_into_level': xp_into_level,
            'xp_for_next': XP_PER_LEVEL,
            'xp_remaining': XP_PER_LEVEL - xp_into_level,
            'pct': pct,
        }

    def add_xp(self, amount):
        """Add XP and persist, returning (old_level, new_level)."""
        old_level = self.get_level()
        self.xp += amount
        self.save()
        new_level = self.get_level()
        return old_level, new_level

    # ── Protein helpers ─────────────────────────────────────────────────────
    def todays_protein(self):
        today_log = ProteinLog.objects.filter(user=self.user, date=date.today()).first()
        return today_log.grams if today_log else 0

    def protein_progress(self):
        consumed = self.todays_protein()
        goal = self.protein_goal or self.calculate_protein_goal()
        pct = round(min((consumed / goal) * 100, 100), 1) if goal else 0
        return {
            'consumed': consumed,
            'goal': goal,
            'remaining': max(round(goal - consumed, 1), 0),
            'pct': pct,
        }

    def __str__(self):
        return f"{self.user.username}'s Profile"


class Workout(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workouts')
    workout_name = models.CharField(max_length=200)
    workout_type = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    exercises = models.TextField(blank=True)
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'id']

    def __str__(self):
        return f"{self.user.username} – {self.workout_name} ({self.date})"


class Progress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress')
    weight = models.FloatField(help_text='Weight in kg')
    notes = models.CharField(max_length=255, blank=True)
    date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['date']

    def __str__(self):
        return f"{self.user.username} – {self.weight}kg on {self.date}"


class ProteinLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='protein_logs')
    date = models.DateField(default=date.today)
    grams = models.FloatField(default=0)

    class Meta:
        ordering = ['date']
        unique_together = ('user', 'date')

    def __str__(self):
        return f"{self.user.username} – {self.grams}g protein on {self.date}"
