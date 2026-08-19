import json

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Lead


class LeadFlowTests(TestCase):
    def test_create_and_filter_and_change_status(self):
        create_url = reverse('leads:create')
        response = self.client.post(create_url, {
            'name': 'Анна',
            'phone': '+7 999 111-22-33',
            'source': Lead.Source.CALL,
            'comment': 'Перезвонить вечером',
        })
        self.assertRedirects(response, reverse('leads:list'))

        lead = Lead.objects.get()
        self.assertEqual(lead.status, Lead.Status.NEW)

        list_response = self.client.get(reverse('leads:list'), {'status': Lead.Status.NEW})
        self.assertContains(list_response, 'Анна')

        status_url = reverse('leads:update_status', args=[lead.pk])
        self.client.post(status_url, {
            'status': Lead.Status.SUCCESS,
            'next': '/?status=new',
        })
        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.SUCCESS)


@override_settings(CRM_API_KEY='test-crm-key')
class CrmLeadApiTests(TestCase):
    def setUp(self):
        self.url = reverse('leads:api_leads')
        self.headers = {'X-API-Key': 'test-crm-key'}

    def test_rejects_missing_api_key(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 401)

    def test_create_and_list_leads(self):
        create = self.client.post(
            self.url,
            data=json.dumps({
                'name': 'Борис',
                'phone': '+7 900 555-44-33',
                'comment': 'Из CRM',
            }),
            content_type='application/json',
            headers=self.headers,
        )
        self.assertEqual(create.status_code, 201)
        body = create.json()
        self.assertEqual(body['name'], 'Борис')
        self.assertEqual(body['source'], Lead.Source.CRM)
        self.assertEqual(body['status'], Lead.Status.NEW)

        listing = self.client.get(self.url, headers=self.headers)
        self.assertEqual(listing.status_code, 200)
        data = listing.json()
        self.assertEqual(data['count'], 1)
        self.assertEqual(data['results'][0]['phone'], '+7 900 555-44-33')
