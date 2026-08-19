from django.test import TestCase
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
