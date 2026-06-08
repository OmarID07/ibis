# Rewritten for SQLite compatibility — ArrayField → JSONField, GinIndex removed

import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='DataSource',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=200)),
                ('source_type', models.CharField(choices=[('osint', 'Open Source Intelligence'), ('sigint', 'Signals Intelligence'), ('humint', 'Human Intelligence'), ('imagery', 'Imagery Intelligence (IMINT)'), ('geoint', 'Geospatial Intelligence (GEOINT)'), ('masint', 'Measurement & Signature Intelligence'), ('social', 'Social Media'), ('api', 'External API'), ('sensor', 'Sensor Data'), ('other', 'Other')], max_length=20)),
                ('description', models.TextField(blank=True)),
                ('url', models.URLField(blank=True)),
                ('api_key', models.CharField(blank=True, max_length=500)),
                ('status', models.CharField(choices=[('active', 'Active'), ('inactive', 'Inactive'), ('error', 'Error')], default='active', max_length=20)),
                ('last_sync', models.DateTimeField(blank=True, null=True)),
                ('sync_frequency_minutes', models.IntegerField(default=60)),
                ('metadata', models.JSONField(blank=True, default=dict)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='Entity',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=500)),
                ('entity_type', models.CharField(choices=[('person', 'Person'), ('organization', 'Organization'), ('location', 'Location'), ('event', 'Event'), ('object', 'Object/Asset'), ('communication', 'Communication'), ('financial', 'Financial'), ('facility', 'Facility'), ('weapon', 'Weapon'), ('vessel', 'Vessel'), ('aircraft', 'Aircraft'), ('vehicle', 'Vehicle'), ('other', 'Other')], max_length=50)),
                ('aliases', models.JSONField(blank=True, default=list)),
                ('description', models.TextField(blank=True)),
                ('classification', models.CharField(choices=[('public', 'Public'), ('restricted', 'Restricted'), ('confidential', 'Confidential'), ('secret', 'Secret'), ('top_secret', 'Top Secret')], default='restricted', max_length=20)),
                ('latitude', models.FloatField(blank=True, null=True)),
                ('longitude', models.FloatField(blank=True, null=True)),
                ('location_name', models.CharField(blank=True, max_length=500)),
                ('confidence_score', models.FloatField(default=0.5)),
                ('attributes', models.JSONField(blank=True, default=dict)),
                ('identifiers', models.JSONField(blank=True, default=dict)),
                ('date_of_birth', models.DateField(blank=True, null=True)),
                ('first_seen', models.DateTimeField(auto_now_add=True)),
                ('last_seen', models.DateTimeField(auto_now=True)),
                ('is_flagged', models.BooleanField(default=False)),
                ('threat_level', models.CharField(choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='low', max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
                ('sources', models.ManyToManyField(blank=True, related_name='entities', to='intelligence.datasource')),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='Indicator',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('indicator_value', models.CharField(max_length=1000)),
                ('indicator_type', models.CharField(choices=[('ip_address', 'IP Address'), ('domain', 'Domain'), ('email', 'Email Address'), ('file_hash', 'File Hash'), ('url', 'URL'), ('phone_number', 'Phone Number'), ('bank_account', 'Bank Account'), ('cryptocurrency', 'Cryptocurrency Address'), ('certificate', 'SSL Certificate'), ('malware_signature', 'Malware Signature'), ('other', 'Other')], max_length=50)),
                ('description', models.TextField(blank=True)),
                ('severity', models.CharField(choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='medium', max_length=20)),
                ('confidence', models.FloatField(default=0.5)),
                ('first_seen', models.DateTimeField(auto_now_add=True)),
                ('last_seen', models.DateTimeField(auto_now=True)),
                ('is_active', models.BooleanField(default=True)),
                ('false_positive', models.BooleanField(default=False)),
                ('tags', models.JSONField(blank=True, default=list)),
                ('metadata', models.JSONField(blank=True, default=dict)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('related_entity', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='indicators', to='intelligence.entity')),
                ('sources', models.ManyToManyField(blank=True, related_name='indicators', to='intelligence.datasource')),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='Pattern',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=500)),
                ('pattern_type', models.CharField(choices=[('network', 'Network/Network Cluster'), ('temporal', 'Temporal Pattern'), ('spatial', 'Spatial Pattern'), ('behavioral', 'Behavioral Signature'), ('communication', 'Communication Pattern'), ('financial', 'Financial Flow'), ('supply_chain', 'Supply Chain'), ('threat_actor_ttps', 'Threat Actor TTPs'), ('anomaly', 'Anomaly'), ('other', 'Other')], max_length=50)),
                ('description', models.TextField()),
                ('confidence_score', models.FloatField(default=0.5)),
                ('significance_score', models.FloatField(default=0.5)),
                ('first_detected', models.DateTimeField(auto_now_add=True)),
                ('last_updated', models.DateTimeField(auto_now=True)),
                ('time_span_days', models.IntegerField(blank=True, null=True)),
                ('size', models.IntegerField(help_text='Number of entities in pattern')),
                ('density', models.FloatField(blank=True, null=True)),
                ('centrality_measures', models.JSONField(blank=True, default=dict)),
                ('analysis', models.TextField(blank=True)),
                ('risk_assessment', models.CharField(choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='low', max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
                ('entities', models.ManyToManyField(related_name='patterns', to='intelligence.entity')),
            ],
            options={'ordering': ['-significance_score', '-created_at']},
        ),
        migrations.CreateModel(
            name='AnalysisReport',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('title', models.CharField(max_length=500)),
                ('report_type', models.CharField(choices=[('threat_assessment', 'Threat Assessment'), ('network_analysis', 'Network Analysis'), ('temporal_analysis', 'Temporal Analysis'), ('spatial_analysis', 'Spatial Analysis'), ('case_briefing', 'Case Briefing'), ('incident_report', 'Incident Report'), ('pattern_discovery', 'Pattern Discovery'), ('anomaly_report', 'Anomaly Report'), ('other', 'Other')], max_length=50)),
                ('description', models.TextField()),
                ('key_findings', models.TextField()),
                ('recommendations', models.TextField(blank=True)),
                ('confidence_level', models.FloatField(default=0.5)),
                ('status', models.CharField(choices=[('draft', 'Draft'), ('review', 'Under Review'), ('published', 'Published'), ('archived', 'Archived')], default='draft', max_length=20)),
                ('priority', models.CharField(choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='medium', max_length=20)),
                ('analysis_start_date', models.DateTimeField()),
                ('analysis_end_date', models.DateTimeField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('attachments', models.JSONField(blank=True, default=list)),
                ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
                ('entities', models.ManyToManyField(blank=True, related_name='analysis_reports', to='intelligence.entity')),
                ('indicators', models.ManyToManyField(blank=True, related_name='analysis_reports', to='intelligence.indicator')),
                ('patterns', models.ManyToManyField(blank=True, related_name='analysis_reports', to='intelligence.pattern')),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='Relationship',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('relationship_type', models.CharField(choices=[('affiliated_with', 'Affiliated With'), ('associated_with', 'Associated With'), ('communicates_with', 'Communicates With'), ('manages', 'Manages'), ('owned_by', 'Owned By'), ('located_at', 'Located At'), ('member_of', 'Member Of'), ('related_to', 'Related To'), ('suspect_contact', 'Suspect Contact'), ('financial_transaction', 'Financial Transaction'), ('meeting', 'Meeting'), ('child_of', 'Child Of'), ('parent_of', 'Parent Of'), ('spouse_of', 'Spouse Of'), ('other', 'Other')], max_length=50)),
                ('description', models.TextField(blank=True)),
                ('confidence_score', models.FloatField(default=0.5)),
                ('strength', models.CharField(choices=[('weak', 'Weak'), ('moderate', 'Moderate'), ('strong', 'Strong')], default='moderate', max_length=20)),
                ('start_date', models.DateTimeField(blank=True, null=True)),
                ('end_date', models.DateTimeField(blank=True, null=True)),
                ('attributes', models.JSONField(blank=True, default=dict)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('source_entity', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='outgoing_relationships', to='intelligence.entity')),
                ('sources', models.ManyToManyField(blank=True, to='intelligence.datasource')),
                ('target_entity', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='incoming_relationships', to='intelligence.entity')),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.AddField(
            model_name='pattern',
            name='relationships',
            field=models.ManyToManyField(blank=True, related_name='patterns', to='intelligence.relationship'),
        ),
        migrations.AddIndex(
            model_name='datasource',
            index=models.Index(fields=['source_type', 'status'], name='intelligenc_source__beeee5_idx'),
        ),
        migrations.AddIndex(
            model_name='entity',
            index=models.Index(fields=['entity_type', 'threat_level'], name='intelligenc_entity__85010c_idx'),
        ),
        migrations.AddIndex(
            model_name='entity',
            index=models.Index(fields=['is_flagged'], name='intelligenc_is_flag_3d5264_idx'),
        ),
        migrations.AddIndex(
            model_name='indicator',
            index=models.Index(fields=['indicator_type', 'is_active', 'severity'], name='intelligenc_indicat_67a332_idx'),
        ),
        migrations.AlterUniqueTogether(
            name='indicator',
            unique_together={('indicator_value', 'indicator_type')},
        ),
        migrations.AddIndex(
            model_name='analysisreport',
            index=models.Index(fields=['report_type', 'status'], name='intelligenc_report__cbe45b_idx'),
        ),
        migrations.AddIndex(
            model_name='analysisreport',
            index=models.Index(fields=['priority', 'confidence_level'], name='intelligenc_priorit_734608_idx'),
        ),
        migrations.AddIndex(
            model_name='relationship',
            index=models.Index(fields=['relationship_type', 'strength'], name='intelligenc_relatio_83b2c3_idx'),
        ),
        migrations.AlterUniqueTogether(
            name='relationship',
            unique_together={('source_entity', 'target_entity', 'relationship_type')},
        ),
        migrations.AddIndex(
            model_name='pattern',
            index=models.Index(fields=['pattern_type', 'risk_assessment'], name='intelligenc_pattern_de217f_idx'),
        ),
    ]