import datetime

from django.test import TestCase
from django.urls import reverse

from .models import Appointment, Destination


class AppointmentFormPageTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name="Lisbon", street="Rua Augusta 1", city="Lisbon",
            zipcode="1100-048", region="Lisboa", country="Portugal",
        )

    def test_create_page_starts_with_empty_fields(self):
        response = self.client.get(reverse("create_appointment", args=[self.destination.id]))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'value="None"')
        self.assertContains(response, 'name="date" class="datepicker" value=""', html=False)
        self.assertContains(response, 'name="notes" class="text" value=""', html=False)

    def test_create_page_keeps_typed_values_after_a_failed_submit(self):
        response = self.client.post(
            reverse("create_appointment", args=[self.destination.id]),
            {"date": "2027-01-15", "notes": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'value="2027-01-15"')
        self.assertNotContains(response, 'value="None"')

    def test_create_appointment_saves_and_redirects(self):
        response = self.client.post(
            reverse("create_appointment", args=[self.destination.id]),
            {"date": "2027-01-15", "notes": "Window seat"},
        )
        self.assertRedirects(response, reverse("destination_detail", args=[self.destination.id]))
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.destination, self.destination)
        self.assertEqual(appointment.date, datetime.date(2027, 1, 15))

    def test_edit_page_shows_saved_values(self):
        appointment = Appointment.objects.create(
            destination=self.destination, date=datetime.date(2027, 1, 15), notes="Window seat",
        )
        response = self.client.get(reverse("edit_appointment", args=[appointment.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'value="2027-01-15"')
        self.assertContains(response, "Window seat")
