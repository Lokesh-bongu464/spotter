from django.test import TestCase, Client


class IndexViewTest(TestCase):
    def test_index_returns_200(self):
        client = Client()
        response = client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'SPOTTER')


class RouteViewValidationTest(TestCase):
    def test_missing_params(self):
        client = Client()
        response = client.get('/api/route/')
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)

    def test_missing_end(self):
        client = Client()
        response = client.get('/api/route/?start=New+York,+NY')
        self.assertEqual(response.status_code, 400)

    def test_missing_start(self):
        client = Client()
        response = client.get('/api/route/?end=Los+Angeles,+CA')
        self.assertEqual(response.status_code, 400)
