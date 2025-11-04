from models import Recommend_causes
from config import db,app
from flask import jsonify
import json

damage_recommendation = [
    {
        "name": "Potholes",
        "Recommendation": [
            "Cold Patch Asphalt",
            "Improved Drainage Systems",
            "Recycled Asphalt Solutions"
        ],
        "Possible_Cause": [
            "Vehicle Damage",
            "Mobility Issues",
            "Increased Risk of Accidents"
        ]
    },
    {
        "name": "Fallen Trees",
        "Recommendation": [
            "Immediate Removal & Clearing",
            "Reinforcement of Weak Trees",
            "Use of Recycled Tree Material"
        ],
        "Possible_Cause": [
            "Safety Hazards",
            "Damage to Property",
            "Environmental Disruptions",
            "Increased Flooding Risk"
        ]
    },
    {
        "name": "Sign Damage",
        "Recommendation": [
            "Regular Inspection & Maintenance",
            "Secure Mounting & Reinforcement",
            "Quick Replacement of Damaged Signs"
        ],
        "Possible_Cause": [
            "Confusion & Navigation Issues",
            "Traffic & Pedestrian Safety Risks",
            "Reduced Campus Organization"
        ]
    },
    {
        "name": "Gutter Damage",
        "Recommendation": [
            "Clean and Remove Debris Regularly",
            "Seal Leaks and Replace Rusted Sections",
            "Install Gutter Guards to Prevent Clogging"
        ],
        "Possible_Cause": [
            "Water Overflow and Wall Damage",
            "Foundation Erosion",
            "Mold Growth and Structural Decay"
        ]
    },
    {
        "name": "Crack",
        "Recommendation": [
            "Seal Small Cracks with Epoxy or Sealant",
            "Assess for Structural Movement",
            "Apply Reinforcement or Resurfacing if Widespread"
        ],
        "Possible_Cause": [
            "Foundation Settlement",
            "Thermal Expansion and Contraction",
            "Water Infiltration"
        ]
    },
    {
        "name": "Roof Damage",
        "Recommendation": [
            "Replace Missing or Broken Shingles",
            "Inspect and Repair Flashing Around Vents",
            "Apply Waterproof Coating for Added Protection"
        ],
        "Possible_Cause": [
            "Water Leaks and Ceiling Stains",
            "Energy Inefficiency",
            "Weakened Roof Structure"
        ]
    },
    {
        "name": "Ceiling Stains",
        "Recommendation": [
            "Identify and Repair Source of Leak",
            "Replace Damaged Drywall or Panels",
            "Apply Stain-Blocking Paint After Drying"
        ],
        "Possible_Cause": [
            "Roof or Plumbing Leaks",
            "Mold or Mildew Growth",
            "Poor Ventilation"
        ]
    },
    {
        "name": "Exposed Wires",
        "Recommendation": [
            "Turn Off Power Supply Immediately",
            "Properly Insulate or Replace Damaged Wiring",
            "Install Protective Conduits and Regularly Inspect Electrical Systems"
        ],
        "Possible_Cause": [
            "Electrical Shock Hazards",
            "Fire Risk",
            "System Malfunction and Power Failures"
        ]
    }
]



with app.app_context():
    for x in damage_recommendation:
        input_data = Recommend_causes(damage_category = x['name'],Recommendation = json.dumps(x['Recommendation']),Possible_Cause=json.dumps(x['Possible_Cause']))
        db.session.add(input_data)
    db.session.commit()
    print("Defined_Datasets_has_been_added")