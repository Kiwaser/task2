from django import forms
from django.core.validators import FileExtensionValidator

from .models import Category, Order

MAX_IMAGE_SIZE = 2 * 1024 * 1024  # 2 МБ
ALLOWED_EXTENSIONS = ['jpg', 'jpeg', 'png', 'bmp']


def validate_image_size(file):
    if file.size > MAX_IMAGE_SIZE:
        raise forms.ValidationError('Размер файла не должен превышать 2 МБ.')


def image_field(label):
    return forms.ImageField(
        label=label,
        validators=[
            FileExtensionValidator(
                ALLOWED_EXTENSIONS,
                message='Допустимые форматы: jpg, jpeg, png, bmp.',
            ),
            validate_image_size,
        ],
        widget=forms.ClearableFileInput(attrs={'accept': '.jpg,.jpeg,.png,.bmp'}),
    )


class ErrorHighlightMixin:
    def full_clean(self):
        super().full_clean()
        if self.is_bound:
            for name in self._errors:
                if name in self.fields:
                    widget = self.fields[name].widget
                    widget.attrs['class'] = (widget.attrs.get('class', '') + ' is-invalid').strip()


class OrderForm(ErrorHighlightMixin, forms.ModelForm):
    image = image_field('Фото помещения или план (jpg, jpeg, png, bmp, до 2 МБ)')

    class Meta:
        model = Order
        fields = ['title', 'description', 'category', 'image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].empty_label = 'Выберите категорию'
        self.fields['category'].queryset = Category.objects.all()


class InProgressForm(ErrorHighlightMixin, forms.Form):
    comment = forms.CharField(label='Комментарий', widget=forms.Textarea(attrs={'rows': 3}))

    def clean_comment(self):
        value = self.cleaned_data['comment'].strip()
        if not value:
            raise forms.ValidationError('Укажите комментарий.')
        return value


class DoneForm(ErrorHighlightMixin, forms.Form):
    design_image = image_field('Изображение созданного дизайна')


class CategoryForm(ErrorHighlightMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if not name:
            raise forms.ValidationError('Укажите название категории.')
        if Category.objects.filter(name__iexact=name).exists():
            raise forms.ValidationError('Такая категория уже существует.')
        return name
