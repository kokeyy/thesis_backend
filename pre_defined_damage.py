from models import Recommend_causes
from config import db,app
from flask import jsonify
import json

damage_recommendation = [
        {"name":'Potholes','Recommendation':['Cold Patch Asphalt','Improved Drainage Systems','Recycled Asphalt Solutions'],'Possible_Cause':['Vehicle Damage','Mobility Issues','Increased Risk of Accidents']},
        {'name':'Fallen Trees','Recommendation':['Immediate Removal & Clearing','Reinforcement of Weak Trees','Use of Recycled Tree Material'],'Possible_Cause':['Safety Hazards','Damage to Property','Environmental Disruptions','Increased Flooding Risk']},
        {'name':'Sign Damage','Recommendation':['Regular Inspection & Maintenance','Secure Mounting & Reinforcement','Quick Replacement of Damaged Signs'],'Possible_Cause':['Confusion & Navigation Issues','Traffic & Pedestrian Safety Risks','Reduced Campus Organization']}
    ]


with app.app_context():
    for x in damage_recommendation:
        input_data = Recommend_causes(damage_category = x['name'],Recommendation = json.dumps(x['Recommendation']),Possible_Cause=json.dumps(x['Possible_Cause']))
        db.session.add(input_data)
    db.session.commit()
    print("Defined_Datasets_has_been_added")