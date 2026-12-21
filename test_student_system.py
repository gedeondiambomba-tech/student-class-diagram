import pytest

from student_system import Course, Student


def test_tc_case_stu_001_enroll_and_list_courses():
    student = Student("STU-101", "Maya Lin", "maya.lin@example.edu")
    course = Course("CS101", "Introduction to Programming")

    student.enroll(course)

    assert student.list_courses() == ["CS101: Introduction to Programming"]
    assert len(student.courses) == 1


def test_duplicate_enrollment_raises_error():
    student = Student("STU-101", "Maya Lin", "maya.lin@example.edu")
    course = Course("CS101", "Introduction to Programming")
    student.enroll(course)

    with pytest.raises(ValueError):
        student.enroll(course)


def test_invalid_email_raises_error():
    with pytest.raises(ValueError):
        Student("STU-101", "Maya Lin", "not-an-email")


def test_empty_fields_raise_error():
    with pytest.raises(ValueError):
        Student(" ", "Maya Lin", "maya.lin@example.edu")

    with pytest.raises(ValueError):
        Course("", "Introduction to Programming")