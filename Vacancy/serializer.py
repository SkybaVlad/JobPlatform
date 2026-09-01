import datetime

from django.core.validators import MinLengthValidator
from rest_framework import serializers
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.validators import UniqueTogetherValidator
from Company.models import Company
from Vacancy.models import Vacancy, VACANCY_STATUS
from base_serializers import StrictSerializer


def deadline_is_less_than_now(deadline):
    if deadline and deadline < datetime.datetime.now(datetime.timezone.utc):
        raise ValidationError("Deadline cannot be less than now")

class VacancySerializer(StrictSerializer):
    company = serializers.PrimaryKeyRelatedField(queryset=Company.objects.all())
    vacancy_name = serializers.CharField(max_length=30, validators=[MinLengthValidator(2)])
    description = serializers.CharField(allow_blank=True)
    salary = serializers.IntegerField(allow_null=True, min_value=0)
    status = serializers.ChoiceField(choices=VACANCY_STATUS, default="Published")
    deadline = serializers.DateTimeField(allow_null=True, validators=[deadline_is_less_than_now])

    class Meta:
        validators = [
            UniqueTogetherValidator(
                queryset=Vacancy.objects.all(),
                fields=['vacancy_name', 'description']
            )
        ]

    def create(self, validated_data):
        recruiter = validated_data.pop('recruiter')
        company = validated_data['company']

        if recruiter.id != company.recruiter_id:
            message = {
                'company': "Recruiter can not create vacancy using not own company"
            }
            raise PermissionDenied(message)

        return Vacancy.objects.create(**validated_data)

    def update(self, instance, validated_data):

        instance.company = validated_data.get('company', instance.company)
        instance.vacancy_name = validated_data.get('vacancy_name', instance.vacancy_name)
        instance.description = validated_data.get('description', instance.description)
        instance.salary = validated_data.get('salary', instance.salary)
        instance.status = validated_data.get('status', instance.status)
        instance.deadline = validated_data.get('deadline', instance.deadline)

        instance.save()
        return instance

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret['id'] = instance.id
        ret['posted_at'] = instance.posted_at
        if ret['deadline']:
            ret['deadline'] = datetime.datetime.fromisoformat(ret['deadline']).isoformat()
        return ret