from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('fitness', '0002_xp_protein_system'),
    ]

    operations = [
        migrations.AddField(
            model_name='userprofile',
            name='workout_level',
            field=models.CharField(
                choices=[
                    ('beginner', 'Beginner — 1 muscle/day (easy)'),
                    ('intermediate', 'Intermediate — 1 muscle/day (higher volume)'),
                    ('final_boss', 'Final Boss — 2 muscles/day (heavy)'),
                ],
                default='beginner',
                help_text='Difficulty tier of the muscle-gain training split',
                max_length=20,
            ),
        ),
    ]
