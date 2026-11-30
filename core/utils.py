from django.utils.text import slugify

AZ_TRANSLIT = str.maketrans({
    'ə': 'e', 'Ə': 'e', 'ı': 'i', 'İ': 'i', 'ş': 's', 'Ş': 's', 'ç': 'c', 'Ç': 'c',
    'ğ': 'g', 'Ğ': 'g', 'ö': 'o', 'Ö': 'o', 'ü': 'u', 'Ü': 'u',
})


def az_slugify(value, max_length=80):
    slug = slugify(str(value).translate(AZ_TRANSLIT))[:max_length].strip('-')
    return slug or 'opportunity'


def unique_slug(model, value, instance_pk=None, max_length=80):
    base = az_slugify(value, max_length - 6)
    slug, n = base, 2
    qs = model.objects.all()
    if instance_pk:
        qs = qs.exclude(pk=instance_pk)
    while qs.filter(slug=slug).exists():
        slug = f'{base}-{n}'
        n += 1
    return slug


def az_fold(value):
    return str(value or '').translate(AZ_TRANSLIT).casefold()
