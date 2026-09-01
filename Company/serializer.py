from django.core.validators import MinLengthValidator
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator
from Company.models import Company
from base_serializers import StrictSerializer


class CompanySerializer(StrictSerializer):
    company_name = serializers.CharField(max_length=100, required=True, validators=[MinLengthValidator(1)])
    description = serializers.CharField(allow_blank=True)

    class Meta:
        validators = [
            UniqueTogetherValidator(
                queryset=Company.objects.all(),
                fields=['company_name', 'description']
            )
        ]

    def create(self, validated_data):
        return Company.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.company_name = validated_data.get('company_name', instance.company_name)
        instance.description = validated_data.get('description', instance.description)
        instance.recruiter = validated_data.get('recruiter', instance.recruiter) # extra db request

        instance.save()
        return instance

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret['id'] = instance.id
        ret['recruiter'] = instance.recruiter_id
        return ret