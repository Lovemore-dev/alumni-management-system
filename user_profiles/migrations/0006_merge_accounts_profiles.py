from django.db import migrations

def copy_profile_data(apps, schema_editor):
    UserProfile = apps.get_model('user_profiles', 'UserProfile')
    AccountsUserProfile = apps.get_model('accounts', 'UserProfile')
    AlumnusProfile = apps.get_model('accounts', 'AlumnusProfile')
    StudentProfile = apps.get_model('accounts', 'StudentProfile')

    for up in UserProfile.objects.select_related('user'):
        try:
            acc_prof = AccountsUserProfile.objects.get(user=up.user)
            up.is_alumni = acc_prof.is_alumni
            up.can_be_mentor = acc_prof.can_be_mentor
        except AccountsUserProfile.DoesNotExist:
            pass

        try:
            alum = AlumnusProfile.objects.get(user=up.user)
            up.graduation_year = alum.graduation_year
            up.program = alum.program or up.program
            if alum.profile_image and not up.profile_image:
                up.profile_image = alum.profile_image
        except AlumnusProfile.DoesNotExist:
            pass

        try:
            stud = StudentProfile.objects.get(user=up.user)
            up.enrollment_year = stud.enrollment_year
            up.program = stud.program or up.program
            if stud.profile_image and not up.profile_image:
                up.profile_image = stud.profile_image
        except StudentProfile.DoesNotExist:
            pass

        up.save()

class Migration(migrations.Migration):

    dependencies = [
        ('user_profiles', '0005_rename_photo_userprofile_profile_image'),     # adjust to your actual previous migration
        ('accounts', '0005_userprofile'),                # replace with real latest accounts migration
    ]

    operations = [
        migrations.RunPython(copy_profile_data, migrations.RunPython.noop),
    ]
