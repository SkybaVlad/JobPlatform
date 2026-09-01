from rest_framework import serializers
from collections.abc import Mapping
from rest_framework.serializers import ValidationError
from rest_framework.settings import api_settings


class StrictSerializer(serializers.Serializer):

    def get_unknown_fields(self, data):
        fields = self.fields.keys()
        return set(data) - set(fields)

    def to_internal_value(self, data):

        result = super().to_internal_value(data)

        unknown_fields = self.get_unknown_fields(data)

        if unknown_fields:
            errors = {}

            for field in unknown_fields:
                errors[field] = [f"Unknown field '{field}'"]

            raise ValidationError(errors)

        return result