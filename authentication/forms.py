import re

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.validators import validate_email

from .models import User

FIO_RE = re.compile(r'^[А-Яа-яЁё\- ]+$')
LOGIN_RE = re.compile(r'^[A-Za-z\-]+$')


class ErrorHighlightMixin:
    """Добавляет CSS-класс is-invalid полям, в которых есть ошибки."""

    def full_clean(self):
        super().full_clean()
        if self.is_bound:
            for name in self._errors:
                if name in self.fields:
                    widget = self.fields[name].widget
                    widget.attrs['class'] = (widget.attrs.get('class', '') + ' is-invalid').strip()


class RegisterForm(ErrorHighlightMixin, forms.Form):
    full_name = forms.CharField(label='ФИО', max_length=150)
    username = forms.CharField(label='Логин', max_length=150)
    email = forms.CharField(label='Email', max_length=254)
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput(render_value=False))
    password2 = forms.CharField(label='Повтор пароля', widget=forms.PasswordInput(render_value=False))
    consent = forms.BooleanField(
        label='Согласие на обработку персональных данных',
        error_messages={'required': 'Необходимо согласие на обработку персональных данных.'},
    )

    def clean_full_name(self):
        value = self.cleaned_data['full_name'].strip()
        if not FIO_RE.match(value):
            raise forms.ValidationError('ФИО может содержать только кириллицу, дефис и пробелы.')
        return value

    def clean_username(self):
        value = self.cleaned_data['username'].strip()
        if not LOGIN_RE.match(value):
            raise forms.ValidationError('Логин может содержать только латинские буквы и дефис.')
        if User.objects.filter(username__iexact=value).exists():
            raise forms.ValidationError('Пользователь с таким логином уже существует.')
        return value

    def clean_email(self):
        value = self.cleaned_data['email'].strip()
        try:
            validate_email(value)
        except forms.ValidationError:
            raise forms.ValidationError('Введите корректный адрес электронной почты.')
        return value

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get('password'), cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Пароли не совпадают.')
        return cleaned

    def save(self):
        cd = self.cleaned_data
        return User.objects.create_user(
            username=cd['username'],
            email=cd['email'],
            password=cd['password'],
            full_name=cd['full_name'],
        )


class LoginForm(ErrorHighlightMixin, AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        'invalid_login': 'Неверный логин или пароль.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Логин'
        self.fields['password'].label = 'Пароль'
