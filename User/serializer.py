from django.contrib.auth.models import Group
from rest_framework.validators import UniqueValidator
from rest_framework import serializers
from rest_framework.serializers import ValidationError

from User.models import ROLE_CHOICES, User
from base_serializers import StrictSerializer


class UserSerializer(StrictSerializer):
    username = serializers.CharField(required=True, validators=[UniqueValidator(queryset=User.objects.all())])
    password = serializers.CharField(required=True, write_only=True)
    role = serializers.ChoiceField(choices=ROLE_CHOICES, required=True)

    def create(self, validated_data):
        user_role = validated_data['role']

        try:
            group = Group.objects.get(name=user_role)
        except Group.DoesNotExist:
            message = f"No group with such name {user_role}"
            raise ValidationError({'role': message})
        else:
            user = User.objects.create_user(**validated_data)
            user.groups.add(group)
            user.save()

        return user

    def update(self, instance, validated_data):
        instance.username = validated_data.get('username', instance.username)
        password = validated_data.get('password', None)

        if password is not None:
            instance.set_password(password)

        instance.save()
        return instance

    def validate_role(self, value):
        if self.instance is None:
            # if user registers
            return value

        # if user want to update user role
        message = "You can't update your role after registration"
        raise ValidationError(message)

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret['id'] = instance.id
        return ret