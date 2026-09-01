from pathlib import Path
import tempfile

from django.test import override_settings
from rest_framework.test import APITestCase
import unittest

from django.conf import settings
from tests.helpers import create_recruiter_for_test, create_candidate_for_test, \
    configure_basic_groups_and_assign_permissions_to_groups, assign_user_to_group, cleanup_directory_content
from Resume.models import resume_upload_to


class RecruiterCandidateGroupsConfiguration(APITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.recruiter = create_recruiter_for_test()
        cls.candidate = create_candidate_for_test()
        configure_basic_groups_and_assign_permissions_to_groups()
        assign_user_to_group(user=cls.recruiter, group_name="Recruiter")
        assign_user_to_group(user=cls.candidate, group_name="Candidate")


class FileStorageManagerForTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = Path(
            cls.enterClassContext(
                tempfile.TemporaryDirectory(
                    dir=settings.BASE_DIR
                )
            )
        )
        cls.enterClassContext(
            override_settings(
                MEDIA_ROOT=cls.temp_dir
            )
        )

        super().setUpClass()

    def setUp(self):
        super().setUp()

        path_to_dir = self.temp_dir / resume_upload_to
        self.addCleanup(cleanup_directory_content, path_to_dir)