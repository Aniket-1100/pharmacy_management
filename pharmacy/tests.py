from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from .models import Alert, Medicine, Sale, Supplier


class SaleModelTests(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name="Test Supplier",
            contact="1234567890",
            email="supplier@example.com",
            address="123 Street",
        )
        self.medicine = Medicine.objects.create(
            name="Pain Reliever",
            batch_no="B001",
            manufacturer="HealthCorp",
            expiry_date="2030-01-01",
            quantity=50,
            price=25.0,
            supplier=self.supplier,
        )
        self.other_medicine = Medicine.objects.create(
            name="Cough Syrup",
            batch_no="B002",
            manufacturer="HealthCorp",
            expiry_date="2030-06-01",
            quantity=20,
            price=15.0,
            supplier=self.supplier,
        )
        self.user = User.objects.create_user(username="pharmacist", password="pass12345")

    def test_sale_creation_decrements_inventory(self):
        sale = Sale.objects.create(medicine=self.medicine, quantity=5, sold_by=self.user)
        self.medicine.refresh_from_db()
        self.assertEqual(self.medicine.quantity, 45)
        self.assertEqual(float(sale.total_amount), 125.0)

    def test_sale_rejects_insufficient_stock(self):
        with self.assertRaises(ValidationError):
            Sale(medicine=self.medicine, quantity=999, sold_by=self.user).save()

    def test_updating_sale_adjusts_stock(self):
        sale = Sale.objects.create(medicine=self.medicine, quantity=10, sold_by=self.user)
        self.medicine.refresh_from_db()
        self.assertEqual(self.medicine.quantity, 40)

        sale.quantity = 6
        sale.save()
        self.medicine.refresh_from_db()
        self.assertEqual(self.medicine.quantity, 44)

    def test_reassign_sale_restores_previous_stock(self):
        sale = Sale.objects.create(medicine=self.medicine, quantity=8, sold_by=self.user)
        sale.medicine = self.other_medicine
        sale.quantity = 5
        sale.save()
        self.medicine.refresh_from_db()
        self.other_medicine.refresh_from_db()
        self.assertEqual(self.medicine.quantity, 50)
        self.assertEqual(self.other_medicine.quantity, 15)


class PharmacyViewsTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.supplier = Supplier.objects.create(
            name="Supplier",
            contact="1234567890",
            email="supplier@example.com",
            address="123 Street",
        )
        self.medicine = Medicine.objects.create(
            name="Antibiotic",
            batch_no="A123",
            manufacturer="HealthCorp",
            expiry_date="2030-01-01",
            quantity=30,
            price=30.0,
            supplier=self.supplier,
        )
        self.user = User.objects.create_user(username="staff", password="pass12345")

    def test_dashboard_view_renders(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('total_medicines', response.context)

    def test_medicines_list_view(self):
        response = self.client.get(reverse('medicines'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Antibiotic")

    def test_add_medicine_view_creates_item(self):
        payload = {
            'name': 'Vitamin C',
            'batch_no': 'V200',
            'manufacturer': 'HealthCorp',
            'expiry_date': '2031-01-01',
            'quantity': 40,
            'price': 12.5,
            'supplier': self.supplier.pk,
        }
        response = self.client.post(reverse('add_medicine'), payload, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Medicine.objects.filter(name='Vitamin C').exists())

    def test_add_sale_view_creates_sale_and_deducts_stock(self):
        payload = {
            'medicine': self.medicine.pk,
            'quantity': 4,
        }
        response = self.client.post(reverse('add_sale'), payload, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Sale.objects.filter(medicine=self.medicine).exists())
        self.medicine.refresh_from_db()
        self.assertEqual(self.medicine.quantity, 26)

    def test_alerts_view_includes_ephemeral_alerts(self):
        self.medicine.quantity = 2
        self.medicine.save()
        Alert.objects.create(type='low_stock', message='Manual alert')
        response = self.client.get(reverse('alerts'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Manual alert')
        self.assertContains(response, 'low (2)')

