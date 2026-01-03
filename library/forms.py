from django import forms
from .models import Team, App, Owner, Tag
from .enums import RenewalFrequency


class TeamForm(forms.ModelForm):
    """Form for creating/editing teams"""

    class Meta:
        model = Team
        fields = ['name', 'description', 'logo', 'currency', 'date_format']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'input input-bordered w-full',
                'placeholder': 'Enter team name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'textarea textarea-bordered w-full',
                'placeholder': 'Describe your team...',
                'rows': 3
            }),
            'logo': forms.FileInput(attrs={
                'class': 'file-input file-input-bordered w-full'
            }),
            'currency': forms.Select(attrs={
                'class': 'select select-bordered w-full'
            }),
            'date_format': forms.TextInput(attrs={
                'class': 'input input-bordered w-full'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['description'].required = False
        self.fields['logo'].required = False


class AppForm(forms.ModelForm):
    """Comprehensive form for creating/editing apps"""

    class Meta:
        model = App
        fields = [
            'name', 'description', 'logo', 'app_url', 'login_url',
            'app_type', 'category', 'owner', 'tags',
            'initial_cost', 'renewal_cost', 'currency', 'renewal_frequency',
            'custom_interval_months',
            'purchase_date', 'renewal_date', 'trial_end_date',
            'is_lifetime_deal', 'is_active', 'is_trial',
            'notes'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'input input-bordered w-full',
                'placeholder': 'App name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'textarea textarea-bordered w-full',
                'placeholder': 'Describe the app...',
                'rows': 3
            }),
            'logo': forms.FileInput(attrs={
                'class': 'file-input file-input-bordered w-full'
            }),
            'app_url': forms.URLInput(attrs={
                'class': 'input input-bordered w-full',
                'placeholder': 'https://example.com'
            }),
            'login_url': forms.URLInput(attrs={
                'class': 'input input-bordered w-full',
                'placeholder': 'https://example.com/login'
            }),
            'app_type': forms.Select(attrs={
                'class': 'select select-bordered w-full'
            }),
            'category': forms.Select(attrs={
                'class': 'select select-bordered w-full'
            }),
            'owner': forms.Select(attrs={
                'class': 'select select-bordered w-full'
            }),
            'tags': forms.SelectMultiple(attrs={
                'class': 'select select-bordered w-full',
                'size': '4'
            }),
            'initial_cost': forms.NumberInput(attrs={
                'class': 'input input-bordered w-full',
                'step': '0.01',
                'min': '0'
            }),
            'renewal_cost': forms.NumberInput(attrs={
                'class': 'input input-bordered w-full',
                'step': '0.01',
                'min': '0'
            }),
            'currency': forms.Select(attrs={
                'class': 'select select-bordered w-full'
            }),
            'renewal_frequency': forms.Select(attrs={
                'class': 'select select-bordered w-full',
                'id': 'id_renewal_frequency'
            }),
            'custom_interval_months': forms.NumberInput(attrs={
                'class': 'input input-bordered w-full',
                'min': '1',
                'id': 'id_custom_interval_months'
            }),
            'purchase_date': forms.DateInput(attrs={
                'class': 'input input-bordered w-full',
                'type': 'date'
            }),
            'renewal_date': forms.DateInput(attrs={
                'class': 'input input-bordered w-full',
                'type': 'date'
            }),
            'trial_end_date': forms.DateInput(attrs={
                'class': 'input input-bordered w-full',
                'type': 'date'
            }),
            'is_lifetime_deal': forms.CheckboxInput(attrs={
                'class': 'checkbox checkbox-primary'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'checkbox checkbox-primary'
            }),
            'is_trial': forms.CheckboxInput(attrs={
                'class': 'checkbox checkbox-primary'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'textarea textarea-bordered w-full',
                'placeholder': 'Additional notes...',
                'rows': 3
            }),
        }

    def __init__(self, *args, team=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.team = team

        # Filter owner and tags by team
        if team:
            self.fields['owner'].queryset = Owner.objects.filter(team=team)
            self.fields['tags'].queryset = Tag.objects.filter(team=team)
        else:
            self.fields['owner'].queryset = Owner.objects.none()
            self.fields['tags'].queryset = Tag.objects.none()

        # Make optional fields explicitly optional
        optional_fields = [
            'description', 'logo', 'app_url', 'login_url',
            'category', 'owner', 'tags',
            'purchase_date', 'renewal_date', 'trial_end_date',
            'custom_interval_months', 'notes'
        ]
        for field in optional_fields:
            self.fields[field].required = False

    def clean(self):
        cleaned_data = super().clean()
        renewal_frequency = cleaned_data.get('renewal_frequency')
        custom_interval_months = cleaned_data.get('custom_interval_months')

        # Validate custom interval
        if renewal_frequency == RenewalFrequency.CUSTOM and not custom_interval_months:
            self.add_error(
                'custom_interval_months',
                'Custom interval (in months) is required when using custom frequency.'
            )

        # Validate lifetime deal logic
        is_lifetime_deal = cleaned_data.get('is_lifetime_deal')
        if is_lifetime_deal and renewal_frequency != RenewalFrequency.ONE_TIME:
            cleaned_data['renewal_frequency'] = RenewalFrequency.ONE_TIME

        return cleaned_data


class AppQuickAddForm(forms.ModelForm):
    """Simplified form for quick app entry"""

    class Meta:
        model = App
        fields = [
            'name', 'app_type', 'renewal_cost', 'currency',
            'renewal_frequency', 'renewal_date'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'input input-bordered w-full',
                'placeholder': 'App name'
            }),
            'app_type': forms.Select(attrs={
                'class': 'select select-bordered w-full'
            }),
            'renewal_cost': forms.NumberInput(attrs={
                'class': 'input input-bordered w-full',
                'step': '0.01',
                'min': '0'
            }),
            'currency': forms.Select(attrs={
                'class': 'select select-bordered w-full'
            }),
            'renewal_frequency': forms.Select(attrs={
                'class': 'select select-bordered w-full'
            }),
            'renewal_date': forms.DateInput(attrs={
                'class': 'input input-bordered w-full',
                'type': 'date'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['renewal_date'].required = False


class OwnerForm(forms.ModelForm):
    """Form for creating/editing software owners/vendors"""

    class Meta:
        model = Owner
        fields = ['name', 'website', 'support_email', 'logo', 'notes']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'input input-bordered w-full',
                'placeholder': 'Vendor name'
            }),
            'website': forms.URLInput(attrs={
                'class': 'input input-bordered w-full',
                'placeholder': 'https://example.com'
            }),
            'support_email': forms.EmailInput(attrs={
                'class': 'input input-bordered w-full',
                'placeholder': 'support@example.com'
            }),
            'logo': forms.FileInput(attrs={
                'class': 'file-input file-input-bordered w-full'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'textarea textarea-bordered w-full',
                'placeholder': 'Additional notes...',
                'rows': 3
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        optional_fields = ['website', 'support_email', 'logo', 'notes']
        for field in optional_fields:
            self.fields[field].required = False


class TagForm(forms.ModelForm):
    """Form for creating/editing tags"""

    class Meta:
        model = Tag
        fields = ['name', 'color']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'input input-bordered w-full',
                'placeholder': 'Tag name'
            }),
            'color': forms.TextInput(attrs={
                'class': 'input input-bordered w-full',
                'type': 'color'
            }),
        }
