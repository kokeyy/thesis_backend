from config import db

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    first_name = db.Column(db.String(80),unique=False,nullable = False)
    last_name = db.Column(db.String(80),unique = False,nullable = False)
    email = db.Column(db.String(120),unique = True,nullable = False)

    def to_json(self):
        return {
            "id":self.id,
            "firstName":self.first_name,
            "lastName":self.last_name,
            "email":self.email,
        }
    
class Recommendation(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    damage_category = db.Column(db.String(80),unique = False, nullable = False)
    Recommendation = db.Column(db.String(250),unique = False, nullable = False)
    Possible_Cause = db.Column(db.String(250),unique = False, nullable = False)

    def to_json(self):
        return {
            "id":self.id,
            "damage_category":self.damage_category,
            "Recommendation":self.Recommendation,
            "Possible_Cause":self.Possible_Cause
        }



"""
To do:
- Add pre-defined solutions on that specific damage
- 
"""