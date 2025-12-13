# damage_recommendations = {
#     "Ceiling Stains": [
#         "Inspect for water leak",
#         "Clean and dry affected area",
#         "Repaint ceiling",
#         "Replace damaged ceiling panel",
#         "Check for mold",
#         "Improve ventilation",
#         "Document damage",
#         "Schedule maintenance",
#         "Monitor after repair",
#         "Check roof for damage"
#     ],
#     "Crack": [
#         "Inspect structural integrity",
#         "Fill crack with appropriate filler",
#         "Repaint wall",
#         "Monitor crack progression",
#         "Check adjacent areas",
#         "Repair plaster",
#         "Document damage",
#         "Check humidity levels",
#         "Install support if needed",
#         "Clean dust and debris"
#     ]
# }

# possible_effect = {
#     'Ceiling Stains':[
#         'Water Damage',
#         'Mold Growth',
#         'Peeling Paint',
#         'Discoloration',
#         'Weakning of Ceiling Material',
#         'Odor Development',
#         'Electrical Hazards',
#         'Pest Attraction',
#         'Higher Repair Costs',
#         'Ceiling Collapse'
#     ],
#     'Crack':[
#         "Structural Weakening",
#         "Water Infiltration",
#         "Foundation Problems",
#         "Energy Loss",
#         "Aesthetic Issues",
#         "Safety Hazards",
#         "Pest Entry",
#         "Mold Growth",
#         "Higher Maintenance Costs",
#         "Legal/Compliance Issues"
#     ]
# }

damage_actor = {
    "Ceiling Stains": "Civil Engineer",
    "Crack": "Civil Engineer",
}

def recommend_actions_with_actor(damagetype):
    # actions = damage_recommendations.get(damagetype,["No recommendations available"])
    # possible = possible_effect.get(damagetype,["No possible effect available"])
    actor = damage_actor.get(damagetype, "N/A")
    return actor