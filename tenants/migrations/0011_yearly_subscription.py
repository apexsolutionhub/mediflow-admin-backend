"""Subscription is paid once a year instead of every quarter.

The tenant, payment and user tables are created by the MediFlow clinic backend (managed = False here), so its
own migration converts their data. This migration changes only what mediflow_admin owns: the pricing catalog
(yearly fee = old quarterly fee x 4) and the module-change fee snapshot. For the unmanaged models it records
the new field names in this app's migration state and runs no SQL.
"""

from django.db import migrations, models
from django.db.models import F


def catalog_to_yearly(apps, schema_editor):
    Rule = apps.get_model("tenants", "SubscriptionPricingRule")
    Rule.objects.update(yearly_fee_etb=F("quarterly_fee_etb") * 4)
    Snapshot = apps.get_model("tenants", "TenantModuleChangeRequest")
    Snapshot.objects.exclude(quarterly_fee_snapshot=None).update(quarterly_fee_snapshot=F("quarterly_fee_snapshot") * 4)


class Migration(migrations.Migration):

    dependencies = [
        ("tenants", "0010_clinic_server_tables"),
    ]

    operations = [
        migrations.RunPython(catalog_to_yearly, migrations.RunPython.noop),
        migrations.RemoveField(model_name="subscriptionpricingrule", name="quarterly_fee_etb"),
        migrations.AlterField(
            model_name="subscriptionpricingrule",
            name="yearly_fee_etb",
            field=models.PositiveIntegerField(default=20000),
        ),
        migrations.RenameField(
            model_name="tenantmodulechangerequest", old_name="quarterly_fee_snapshot", new_name="yearly_fee_snapshot"
        ),
        # Unmanaged table owned by the clinic backend: state only, no SQL.
        migrations.RenameField(model_name="tenantpaymentsubmission", old_name="quarter_number", new_name="year_number"),
    ]
