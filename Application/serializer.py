import datetime

from rest_framework import serializers

from Application.models import Application, APPLICATION_STATUS
from Resume.models import Resume
from Vacancy.models import Vacancy
from base_serializers import StrictSerializer


class VacancyApplicationSerializer(StrictSerializer):
    resume = serializers.PrimaryKeyRelatedField(queryset=Resume.objects.all())
    status = serializers.ChoiceField(choices=APPLICATION_STATUS, required=False, default="Pending")

    def update(self, instance, validated_data):

        if instance.status == "Withdrawn":
            raise serializers.ValidationError({"non_field_error": "Can not update withdrawn application"})

        if 'resume' in validated_data:
            raise serializers.ValidationError({"resume": "Recruiter can not update application's resume"})

        status = validated_data.get("status", None)

        if status:
            if status == "Withdrawn" or status == "Pending":
                raise serializers.ValidationError({"status": "Recruiter can not set Withdraw or Pending status"})

            instance.status = status
            instance.save()

        return instance

    def create(self, validated_data):
        vacancy = validated_data['vacancy']

        if vacancy.status != "Published":
            raise serializers.ValidationError({"vacancy": "Vacancy must be published"})

        if vacancy.deadline:
            if vacancy.deadline < datetime.datetime.now(tz=datetime.timezone.utc):
                raise serializers.ValidationError({"vacancy": "Vacancy has expired deadline"})

        status = validated_data.get('status')

        if status and status != "Pending":
            raise serializers.ValidationError({'status':"Candidate can create application only with status='Pending'"})

        resume = validated_data.get('resume')

        if resume and resume.candidate_id != validated_data.get('candidate').id:
            raise serializers.ValidationError({'resume': 'Candidate can not create application using not own resume'})

        return Application.objects.create(**validated_data)

    def to_representation(self, instance):
        ret = super().to_representation(instance)

        ret['id'] = instance.id
        ret['candidate'] = instance.candidate_id
        ret['posted_at'] = instance.posted_at
        ret['vacancy'] = instance.vacancy_id

        return ret

class WithdrawApplicationSerializer(StrictSerializer):
    def update(self, instance, validated_data):

        if instance.status == "Withdrawn":
            raise serializers.ValidationError("")

        instance.status = "Withdrawn"
        instance.save()

        return instance

    def to_representation(self, instance):
        ret = super().to_representation(instance)

        ret['id'] = instance.id
        ret['candidate'] = instance.candidate_id
        ret['posted_at'] = instance.posted_at
        ret['vacancy'] = instance.vacancy_id
        ret['resume'] = instance.resume_id
        ret['status'] = instance.status

        return ret

class UserApplicationSerializer(StrictSerializer):
    resume = serializers.PrimaryKeyRelatedField(queryset=Resume.objects.all())
    vacancy = serializers.PrimaryKeyRelatedField(queryset=Vacancy.objects.all())
    status = serializers.ChoiceField(choices=APPLICATION_STATUS, required=False, default="Pending")

    def update(self, instance, validated_data):
        if instance.status == "Withdrawn":
            raise serializers.ValidationError({"non_field_error": "Can not update withdrawn application"})

        if 'status' in validated_data:
            raise serializers.ValidationError("Candidate can't update status of application except withdraw application")

        instance.vacancy = validated_data.get('vacancy', instance.vacancy)
        instance.resume = validated_data.get('resume', instance.resume)
        instance.save()

        return instance

    def to_representation(self, instance):
        ret = super().to_representation(instance)

        ret['id'] = instance.id
        ret['candidate'] = instance.candidate_id
        ret['posted_at'] = instance.posted_at

        return ret