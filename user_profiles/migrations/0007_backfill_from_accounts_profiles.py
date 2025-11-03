from django.db import migrations

def copy_profile_data(apps, schema_editor):
    UserProfile = apps.get_model('user_profiles', 'UserProfile')
    StudentProfile = apps.get_model('accounts', 'StudentProfile')
    AlumnusProfile = apps.get_model('accounts', 'AlumnusProfile')

    # Helper to only set fields if empty
    def set_if_empty(obj, field, value):
        if hasattr(obj, field):
            cur = getattr(obj, field)
            if (cur is None or cur == '') and value not in (None, ''):
                setattr(obj, field, value)

    # First copy from StudentProfile
    for sp in StudentProfile.objects.select_related('user'):
        up, _ = UserProfile.objects.get_or_create(user=sp.user)
        set_if_empty(up, 'enrollment_year', sp.enrollment_year)
        set_if_empty(up, 'program', sp.program)
        set_if_empty(up, 'profile_image', sp.profile_image)
        up.save()

    # Then overlay AlumnusProfile (so it wins if there’s overlap)
    for ap in AlumnusProfile.objects.select_related('user'):
        up, _ = UserProfile.objects.get_or_create(user=ap.user)
        set_if_empty(up, 'graduation_year', ap.graduation_year)
        set_if_empty(up, 'program', ap.program)
        set_if_empty(up, 'profile_image', ap.profile_image)
        up.save()

def noop(apps, schema_editor):
    pass

class Migration(migrations.Migration):

    dependencies = [
        ('user_profiles', '0006_merge_accounts_profiles'),   # your last applied migration in user_profiles
        ('accounts', '0006_delete_userprofile'),             # your latest migration in accounts
    ]

    operations = [
        migrations.RunPython(copy_profile_data, noop),
    ]
