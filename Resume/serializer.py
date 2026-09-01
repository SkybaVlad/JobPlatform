from rest_framework import serializers
import magic

from base_serializers import StrictSerializer
from Resume.models import Resume
from tests.helpers import (extract_file_extension_from_file_name,
                           extract_file_content_type,
                           is_allowed_file_extension,
                           is_allowed_content_type,
is_doc_file_check_using_bytes, is_docx_file_check_using_bytes
                           )


class ResumeSerializer(StrictSerializer):
    resume_file = serializers.FileField(allow_empty_file=False, required=True, use_url=False)

    def validate_resume_file(self, value):

        extension_from_file_name = extract_file_extension_from_file_name(value.name)

        if not is_allowed_file_extension(extension_from_file_name):
            raise serializers.ValidationError("File extension is not allowed")

        content_type = extract_file_content_type(value)

        if not is_allowed_content_type(content_type):
            raise serializers.ValidationError("Content type is not allowed")

        buffer = value.read()
        value.seek(0)

        real_content_type = magic.from_buffer(buffer, mime=True)

        # problem with identifying docx/doc files so check it directly
        if real_content_type == "application/octet-stream":
            if is_doc_file_check_using_bytes(buffer):
                real_content_type = "application/msword"
            elif is_docx_file_check_using_bytes(buffer):
                real_content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

        if not is_allowed_content_type(real_content_type):
            raise serializers.ValidationError(
                "File mustn't have '{}' content_type".format(real_content_type)
            )

        return value

    def create(self, validated_data):
        return Resume.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.resume_file = validated_data.get("resume_file", instance.resume_file)
        instance.save()
        return instance

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret['id'] = instance.id
        ret['candidate'] = instance.candidate.id
        return ret