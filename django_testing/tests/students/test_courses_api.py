# tests/courses/test_courses_api.py
import pytest
from rest_framework import status
from students.models import Course

@pytest.mark.django_db
class TestCourseAPI:

    def test_retrieve_course(self, api_client, course_factory):
        course = course_factory(name="Python Basics", id=1)
        response = api_client.get(f'/api/courses/{course.id}/')

        assert response.status_code == status.HTTP_200_OK
        assert response.json()['name'] == "Python Basics"

    def test_list_courses(self, api_client, course_factory):
        course_factory.create_batch(3)
        response = api_client.get('/api/courses/')

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 3

    def test_filter_courses_by_id(self, api_client, course_factory):
        course1 = course_factory(id=10)
        course_factory(id=20)

        response = api_client.get('/api/courses/', data={'id': course1.id})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 1
        assert response.json()[0]['id'] == course1.id

    def test_filter_courses_by_name(self, api_client, course_factory):
        course_factory(name="Django Advanced")
        course_factory(name="Flask Basics")

        response = api_client.get('/api/courses/', data={'name': 'Django'})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 1

    def test_create_course(self, api_client):
        data = {'name': 'New Course', 'description': 'Test'}
        response = api_client.post('/api/courses/', data, format='json')

        assert response.status_code == status.HTTP_201_CREATED
        assert Course.objects.filter(name='New Course').exists()

    def test_update_course(self, api_client, course_factory):
        course = course_factory(name="Old Name")
        data = {'name': 'Updated', 'description': course.description}

        response = api_client.patch(f'/api/courses/{course.id}/', data, format='json')

        assert response.status_code == status.HTTP_200_OK
        course.refresh_from_db()
        assert course.name == 'Updated'

    def test_delete_course(self, api_client, course_factory):
        course = course_factory()
        response = api_client.delete(f'/api/courses/{course.id}/')

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Course.objects.filter(id=course.id).exists()