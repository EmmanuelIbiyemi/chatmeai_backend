from index import db_table

class User(db_table.Model):
    __tablename__ = 'ai_users'

    id = db_table.Column(db_table.String,  nullable=False)
    username = db_table.Column(db_table.String(256),  nullable=False)
    email = db_table.Column(db_table.String(256), primary_key=True,  nullable=False)
    password = db_table.Column(db_table.String(256),  nullable=False)
    
