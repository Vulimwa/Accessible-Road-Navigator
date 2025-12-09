"""
Sample data for ARN database seeding
"""
import json
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'arn.settings')
import django
django.setup()

from django.contrib.auth import get_user_model
from apps.features.models import InfrastructureFeature
from apps.reports.models import Report
from django.contrib.gis.geos import Point

User = get_user_model()

# Sample features GeoJSON
SAMPLE_FEATURES = [
    {
        "name": "Nairobi CBD Footbridge",
        "feature_type": "footbridge",
        "status": "good",
        "location": {"lat": -1.2831, "lon": 36.8172},
        "street_address": "Tom Mboya Street",
        "area_landmark": "Central Business District",
        "county": "Nairobi",
        "description": "Well-maintained pedestrian footbridge crossing Tom Mboya Street",
        "accessibility_score": 85.0
    },
    {
        "name": "Westlands Zebra Crossing",
        "feature_type": "zebra_crossing",
        "status": "poor",
        "location": {"lat": -1.2647, "lon": 36.8040},
        "street_address": "Westlands Avenue",
        "area_landmark": "Westlands Shopping Centre",
        "county": "Nairobi",
        "description": "Zebra crossing with faded paint, needs repainting",
        "accessibility_score": 55.0
    },
    {
        "name": "Parklands Pedestrian Ramp",
        "feature_type": "pedestrian_ramp",
        "status": "good",
        "location": {"lat": -1.2468, "lon": 36.7896},
        "street_address": "Limuru Road",
        "area_landmark": "Parklands",
        "county": "Nairobi",
        "description": "Accessible ramp with tactile paving",
        "accessibility_score": 92.0
    },
    {
        "name": "Kilimani Footbridge",
        "feature_type": "footbridge",
        "status": "dangerous",
        "location": {"lat": -1.2723, "lon": 36.7754},
        "street_address": "Argwings Kodhek Road",
        "area_landmark": "Kilimani",
        "county": "Nairobi",
        "description": "Footbridge with broken steps and railings",
        "accessibility_score": 20.0,
        "safety_notes": "UNSAFE - Avoid using. Repairs needed immediately."
    },
    {
        "name": "Upper Hill Tactile Paving",
        "feature_type": "tactile_paving",
        "status": "good",
        "location": {"lat": -1.2868, "lon": 36.7986},
        "street_address": "Valley Road",
        "area_landmark": "Upper Hill",
        "county": "Nairobi",
        "description": "Tactile paving for visually impaired at intersection",
        "accessibility_score": 88.0
    },
    {
        "name": "Mombasa Road Crossing",
        "feature_type": "crossing_without_infrastructure",
        "status": "dangerous",
        "location": {"lat": -1.3142, "lon": 36.7654},
        "street_address": "Mombasa Road",
        "area_landmark": "Industrial Area",
        "county": "Nairobi",
        "description": "Busy road crossing without pedestrian infrastructure",
        "accessibility_score": 10.0,
        "safety_notes": "High-traffic area. Pedestrian infrastructure needed."
    },
    {
        "name": "Karen Zebra Crossing",
        "feature_type": "zebra_crossing",
        "status": "good",
        "location": {"lat": -1.3267, "lon": 36.6896},
        "street_address": "Karen Road",
        "area_landmark": "Karen",
        "county": "Nairobi",
        "description": "Well-maintained zebra crossing with clear markings",
        "accessibility_score": 90.0
    },
    {
        "name": "Langata Ramp",
        "feature_type": "pedestrian_ramp",
        "status": "poor",
        "location": {"lat": -1.3456, "lon": 36.6745},
        "street_address": "Langata Road",
        "area_landmark": "Langata",
        "county": "Nairobi",
        "description": "Ramp with damaged surface and poor drainage",
        "accessibility_score": 45.0
    },
    {
        "name": "Mombasa Footbridge",
        "feature_type": "footbridge",
        "status": "good",
        "location": {"lat": -4.0385, "lon": 39.6682},
        "street_address": "Moi Avenue",
        "area_landmark": "Mombasa City Centre",
        "county": "Mombasa",
        "description": "Coastal city footbridge with ocean views",
        "accessibility_score": 79.0
    },
    {
        "name": "Kisumu Traffic Signal",
        "feature_type": "traffic_signal",
        "status": "good",
        "location": {"lat": -0.1022, "lon": 34.7617},
        "street_address": "Oginga Odinga Street",
        "area_landmark": "Kisumu CBD",
        "county": "Kisumu",
        "description": "Pedestrian signal with audio assistance",
        "accessibility_score": 94.0
    }
]

# Sample reports
SAMPLE_REPORTS = [
    {
        "category": "missing_zebra",
        "severity": "high",
        "location": {"lat": -1.2900, "lon": 36.8100},
        "description": "Zebra paint is completely worn off at this busy intersection",
        "street_address": "Moi Avenue",
        "area_landmark": "Central Business District"
    },
    {
        "category": "broken_bridge",
        "severity": "critical",
        "location": {"lat": -1.2750, "lon": 36.7800},
        "description": "Third step is missing and railing is damaged. Very dangerous!",
        "street_address": "Argwings Kodhek Road",
        "area_landmark": "Kilimani"
    },
    {
        "category": "blocked_walkway",
        "severity": "medium",
        "location": {"lat": -1.2700, "lon": 36.8050},
        "description": "Sidewalk blocked by construction materials. No alternative route.",
        "street_address": "Westlands Avenue",
        "area_landmark": "Westlands"
    },
    {
        "category": "poor_visibility",
        "severity": "high",
        "location": {"lat": -1.2600, "lon": 36.7900},
        "description": "Intersection lacks street lighting after 6 PM",
        "street_address": "Limuru Road",
        "area_landmark": "Parklands"
    },
    {
        "category": "no_tactile_paving",
        "severity": "medium",
        "location": {"lat": -1.2800, "lon": 36.8200},
        "description": "Pedestrian crossing has no tactile indicators for visually impaired",
        "street_address": "Tom Mboya Street",
        "area_landmark": "CBD"
    }
]

def create_sample_data():
    print("Creating sample users...")
    
    # Create users
    admin_user, _ = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@arn.local',
            'role': 'admin',
            'is_staff': True,
            'is_superuser': True
        }
    )
    admin_user.set_password('admin123')
    admin_user.save()
    
    planner_user, _ = User.objects.get_or_create(
        username='planner',
        defaults={
            'email': 'planner@arn.local',
            'role': 'planner'
        }
    )
    planner_user.set_password('planner123')
    planner_user.save()
    
    reporter_user, _ = User.objects.get_or_create(
        username='reporter',
        defaults={
            'email': 'reporter@arn.local',
            'role': 'reporter'
        }
    )
    reporter_user.set_password('reporter123')
    reporter_user.save()
    
    print(f"Created users: admin, planner, reporter")
    
    print("Creating sample features...")
    for feature_data in SAMPLE_FEATURES:
        lat = feature_data['location']['lat']
        lon = feature_data['location']['lon']
        
        feature, created = InfrastructureFeature.objects.get_or_create(
            name=feature_data['name'],
            defaults={
                'feature_type': feature_data['feature_type'],
                'status': feature_data['status'],
                'location': Point(lon, lat, srid=4326),
                'street_address': feature_data['street_address'],
                'area_landmark': feature_data['area_landmark'],
                'county': feature_data['county'],
                'description': feature_data['description'],
                'accessibility_score': feature_data['accessibility_score'],
                'created_by': admin_user,
                'verified': True,
                'verified_by': admin_user
            }
        )
        if created:
            print(f"  Created: {feature.name}")
    
    print("Creating sample reports...")
    for report_data in SAMPLE_REPORTS:
        lat = report_data['location']['lat']
        lon = report_data['location']['lon']
        
        report, created = Report.objects.get_or_create(
            description=report_data['description'],
            defaults={
                'category': report_data['category'],
                'severity': report_data['severity'],
                'location': Point(lon, lat, srid=4326),
                'street_address': report_data['street_address'],
                'area_landmark': report_data['area_landmark'],
                'reported_by': reporter_user,
                'status': 'approved',
                'approved_by': admin_user
            }
        )
        if created:
            print(f"  Created: {report.category} report")
    
    print("\nSample data creation complete!")
    print("Users created:")
    print("  - admin (admin@arn.local) password: admin123")
    print("  - planner (planner@arn.local) password: planner123")
    print("  - reporter (reporter@arn.local) password: reporter123")

if __name__ == '__main__':
    create_sample_data()
