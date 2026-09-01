import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from django.contrib.auth.models import Group, Permission
from django.core.files.uploadedfile import SimpleUploadedFile

from JobPlatform import settings
from JobPlatform.settings import BASE_DIR
from User import models as user_models
from Company import models as company_models
from Vacancy import models as vacancy_models
from Application import models as application_models
from Resume import models as resume_models


allowed_file_extensions = ["pdf", "doc", "docx"]

path_to_test_files_directory = str((Path(BASE_DIR) / "tests" / "files").resolve())

content_types_for_allowed_file_extensions = {
    "doc": "application/msword",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "pdf": "application/pdf"
}

allowed_content_types = [
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/pdf"
]

def is_allowed_file_extension(extension: str):
    if not isinstance(extension, str):
        raise TypeError("extension must be a string")
    if extension not in allowed_file_extensions:
        return False
    return True

def extract_file_extension_from_file_name(filename: str):
    if not isinstance(filename, str):
        raise TypeError("filename must be a string")
    return filename.split(".")[-1]

def extract_file_content_type(file_obj):
    if not hasattr(file_obj, 'content_type'):
        raise ValueError("file_obj does not have content_type attribute")
    if file_obj.content_type is None:
        raise ValueError("content_type cannot be None")
    return file_obj.content_type

def is_allowed_content_type(content_type: str):
    if not isinstance(content_type, str):
        raise TypeError("content_type must be a string")
    if content_type not in allowed_content_types:
        return False
    return True

def collect_all_file_names_inside_dir(path_to_dir: str | Path):

    if not isinstance(path_to_dir, str) and not isinstance(path_to_dir, Path):
        raise TypeError("path_to_dir must be a string or Path")

    if not isinstance(path_to_dir, Path):
        path_to_dir = Path(path_to_dir)

    if path_to_dir.is_dir():
        all_file_names_inside_dir = [f.name for f in path_to_dir.iterdir() if f.is_file()]  # collect all file names inside dir
        return all_file_names_inside_dir
    else:
        raise NotADirectoryError


def cleanup_directory_content(path_to_dir):
    if not isinstance(path_to_dir, Path) and not isinstance(path_to_dir, str):
        raise TypeError("path_to_dir must be a string or Path")

    if not isinstance(path_to_dir, Path):
        path_to_dir = Path(path_to_dir)

    if not path_to_dir.exists():
        return None

    if not path_to_dir.is_dir():
        raise ValueError(f"Provided path={path_to_dir.absolute()} is not a directory")

    for path_obj in path_to_dir.iterdir():
        if path_obj.is_dir():
            cleanup_directory_content(path_obj)
            path_obj.rmdir()
        else:
            path_obj.unlink(missing_ok=True)

    return None

def get_path_to_test_exe_file() -> Path:
    path_to_exe = Path(path_to_test_files_directory) / "resume.exe"
    path = Path(path_to_exe)
    if not path.exists():
        raise FileNotFoundError()
    if not path.is_file():
        raise FileNotFoundError()
    return settings.BASE_DIR / path

def get_path_to_test_docx_file():
    path = Path(path_to_test_files_directory) / "resume.docx"
    if not path.exists():
        raise FileNotFoundError()
    if not path.is_file():
        raise FileNotFoundError()
    return str(path.resolve())

def create_dir(path_to_dir: str | Path):
    if not isinstance(path_to_dir, str):
        if not isinstance(path_to_dir, Path):
            raise TypeError("path_to_dir must be a string or Path")
    else:
        path_to_dir = Path(path_to_dir)

    path_to_dir.mkdir(parents=True, exist_ok=True)

def get_path_to_directory_where_all_test_resume_files_should_be_stored():
    path = path_to_test_files_directory
    if not isinstance(path, Path):
        path = Path(path)
    if not path.exists():
        pass
    if not path.is_dir():
        raise NotADirectoryError()
    return path.resolve()

def get_path_to_the_pdf_file():
    path_to_pdf_file = Path(path_to_test_files_directory) / get_pdf_file_name()
    if not path_to_pdf_file.exists():
        raise FileNotFoundError()
    if not path_to_pdf_file.is_file():
        raise FileNotFoundError()
    return str(path_to_pdf_file.resolve())

def get_path_to_the_doc_file():
    path_to_doc_file = Path(path_to_test_files_directory) / get_doc_file_name()
    if not path_to_doc_file.exists():
        raise FileNotFoundError()
    if not path_to_doc_file.is_file():
        raise FileNotFoundError()
    return str(path_to_doc_file.resolve())

def get_path_to_the_docx_file():
    path_to_docx_file = Path(path_to_test_files_directory) / get_docx_file_name()
    if not path_to_docx_file.exists():
        raise FileNotFoundError()
    if not path_to_docx_file.is_file():
        raise FileNotFoundError()
    return str(path_to_docx_file.resolve())

def get_doc_file_name():
    return "resume.doc"

def get_docx_file_name():
    return "resume.docx"

def get_pdf_file_name():
    return "resume.pdf"


def get_content_in_bytes_from_file(path_to_file: str | Path) -> bytes:
    if not is_valid_type_of_path:
        raise TypeError("path_to_file must be a string or a Path object")
    if isinstance(path_to_file, str):
        path_to_file = Path(path_to_file)
    if not path_to_file.exists():
        raise FileNotFoundError()
    if not path_to_file.is_file():
        raise FileNotFoundError()
    with path_to_file.open("rb") as f:
        return f.read()

def is_valid_type_of_path(path_to_file: str | Path) -> bool:
    if not isinstance(path_to_file, str) and not isinstance(path_to_file, Path):
        return False
    return True

def collect_values_of_specific_field_from_response(response_json: list[dict], key_name: str) -> list:
    if not isinstance(key_name, str):
        raise TypeError("field_name must be a string")
    return list(map(lambda dict_object: dict_object.get(key_name), response_json))

def collect_dict_keys_from_response(response_json: list[dict] | list) -> list:

    is_list = isinstance(response_json, list)
    is_dict = isinstance(response_json, dict)

    if not is_list and not is_dict:
        raise TypeError("response_json must be a list or dict")

    if is_list:
        if len(response_json) == 0:
            raise ValueError("Empty list in response")
        return response_json[0].keys()
    else:
        return response_json.keys()

def is_doc_file_check_using_bytes(buffer: bytes) -> bool:
    if buffer.startswith(b'\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1'):
        return True
    return False

def is_docx_file_check_using_bytes(buffer: bytes) -> bool:
    if buffer.startswith(b'\x50\x4B\x03\x04'):
        return True
    return False

def get_tokens_for_user(user):
    if not user.is_active:
      raise AuthenticationFailed("User is not active")

    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

def is_valid_token(token:str, token_name):
    if not isinstance(token, str):
        raise TypeError(f"Token must be a string")
    if token_name == "Refresh":
        RefreshToken(token=token)
        return True
    if token_name == "Access":
        AccessToken(token=token)
        return True
    return False

def validate_user_params_types(username: str, password: str, role: str):
    if not isinstance(username, str):
        raise TypeError("Username must be a string")
    if not isinstance(password, str):
        raise TypeError("Password must be a string")
    if not isinstance(role, str):
        raise TypeError("Role must be a string")

def create_recruiter_for_test(username="TestRecruiter", password="TestPassword", role="Recruiter"):
    validate_user_params_types(username, password, role)
    if role != "Recruiter":
        raise ValueError("Role must be one of 'Recruiter', 'Candidate'")
    return user_models.User.objects.create_user(
        username=username,
        password=password,
        role=role
    )

def create_candidate_for_test(username="TestCandidate", password="TestPassword", role="Candidate"):
    validate_user_params_types(username, password, role)
    if role != "Candidate":
        raise ValueError("Role must be one of 'Recruiter', 'Candidate'")
    return user_models.User.objects.create_user(
        username=username,
        password=password,
        role=role
    )

def create_company_for_test(
        recruiter: user_models.User,
        company_name="TestCompany",
        description="Test Company Description"
):
    if not isinstance(recruiter, user_models.User):
        raise TypeError("Recruiter must be a User")
    if recruiter.role != "Recruiter":
        raise ValueError("Role must be 'Recruiter'")
    if not isinstance(company_name, str):
        raise TypeError("Company name must be a string")
    if not isinstance(description, str):
        raise TypeError("Description must be a string")
    return company_models.Company.objects.create(
        company_name=company_name,
        description=description,
        recruiter=recruiter
    )


def create_vacancy_for_test(
        company, vacancy_name="VacancyTestName",
        description="VacancyTestDescription",
        salary=None, status="Published", deadline=None
):
    if not isinstance(company, company_models.Company):
        raise TypeError("Company must be a Company")
    if not isinstance(vacancy_name, str):
        raise TypeError("Vacancy name must be a string")
    if not isinstance(description, str):
        raise TypeError("Description must be a string")
    if not isinstance(salary, int) and salary is not None:
        raise TypeError("Salary must be a int or None")
    if not isinstance(status, str):
        raise TypeError("Status must be a string")
    if status not in ["Published", "Archived", "Closed"]:
        raise ValueError("Status must be one of 'Published', 'Archived', 'Closed'")
    if not isinstance(deadline, datetime.datetime) and deadline is not None:
        raise TypeError("Deadline must be a datetime.datetime or None")

    return vacancy_models.Vacancy.objects.create(
        company=company,
        vacancy_name=vacancy_name,
        description=description,
        salary=salary,
        status=status,
        deadline=deadline
    )


def create_application_for_test(candidate, vacancy, resume, status="Pending"):
    if not isinstance(candidate, user_models.User):
        raise TypeError("Candidate must be of type User")
    if candidate.role != "Candidate":
        raise ValueError("Candidate must has role 'Candidate'")
    if not isinstance(vacancy, vacancy_models.Vacancy):
        raise TypeError("Vacancy must be of type Vacancy")
    if not isinstance(resume, resume_models.Resume):
        raise TypeError("Resume must be of type Resume")
    if not isinstance(status, str):
        raise TypeError("Status must be a string")
    return application_models.Application.objects.create(
        candidate=candidate,
        vacancy=vacancy,
        resume=resume,
        status=status
    )


def create_resume_for_test(
        candidate, resume_file
):
    if not isinstance(candidate, user_models.User):
        raise TypeError("Candidate must be of type User")
    if candidate.role != "Candidate":
        raise ValueError("Candidate must has role 'Candidate'")

    return resume_models.Resume.objects.create(
        candidate=candidate,
        resume_file=resume_file
    )

def validate_endpoint_type(endpoint: str):
    if not isinstance(endpoint, str):
        raise TypeError('endpoint must be a string')

def create_group(name: str):
    if not isinstance(name, str):
        raise TypeError('name must be a string')
    return Group.objects.create(name=name)

list_of_permissions_for_candidate_group = [

    "add_application",
    "change_application",
    "withdraw_application",
    "view_application",

    "view_vacancy",

    "view_resume",
    "add_resume",
    "change_resume",
    "delete_resume",

    "view_company"
]

list_of_permissions_for_recruiter_group = [
    "add_company",
    "change_company",
    "delete_company",
    "view_company",

    "add_vacancy",
    "change_vacancy",
    "delete_vacancy",

    "change_application",
    "view_application"
]

def get_permissions_for_candidate_group():
    return [Permission.objects.get(codename=perm) for perm in list_of_permissions_for_candidate_group]

def get_permissions_for_recruiter_group():
    return [Permission.objects.get(codename=perm) for perm in list_of_permissions_for_recruiter_group]

def create_permissions_for_group(group: Group, permissions: list[Permission]):
    if not isinstance(group, Group):
        raise TypeError('group must be a Group')

    if not isinstance(permissions, list):
        raise TypeError('permissions must be a list')

    for permission in permissions:
        group.permissions.add(permission)

    group.save()


def configure_basic_groups_and_assign_permissions_to_groups():
    candidate_group = create_group(name="Candidate")
    recruiter_group = create_group(name="Recruiter")

    candidate_permissions = get_permissions_for_candidate_group()
    recruiter_permissions = get_permissions_for_recruiter_group()

    create_permissions_for_group(candidate_group, candidate_permissions)
    create_permissions_for_group(recruiter_group, recruiter_permissions)

def assign_user_to_group(user, group_name):
    group = Group.objects.get(name=group_name)
    user.groups.add(group)
    user.save()

def generate_simple_uploaded_pdf_file(pdf_file_name: None | str = None, content: None | bytes = None) -> SimpleUploadedFile:
    content_type = 'application/pdf'
    if pdf_file_name is None:
        pdf_file_name = get_pdf_file_name()
    path_to_pdf_file = get_path_to_the_pdf_file()
    if content is None:
        content = get_content_in_bytes_from_file(path_to_pdf_file)
    return SimpleUploadedFile(
        name=pdf_file_name,
        content=content,
        content_type=content_type
    )

def generate_simple_uploaded_docx_file(docx_file_name: None | str = None) -> SimpleUploadedFile:
    content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    if docx_file_name is None:
        docx_file_name = get_docx_file_name()
    path_to_docx_file = get_path_to_the_docx_file()
    content = get_content_in_bytes_from_file(path_to_docx_file)
    return SimpleUploadedFile(
        name=docx_file_name,
        content=content,
        content_type=content_type
    )

def generate_simple_uploaded_doc_file(doc_file_name: None | str = None) -> SimpleUploadedFile:
    content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    if doc_file_name is None:
        doc_file_name = get_doc_file_name()
    path_to_doc_file = get_path_to_the_doc_file()
    content = get_content_in_bytes_from_file(path_to_doc_file)
    return SimpleUploadedFile(
        name=doc_file_name,
        content=content,
        content_type=content_type
    )
